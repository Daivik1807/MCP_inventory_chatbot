import os
import json
from django.shortcuts import render
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Count, Max
from core.agent import run_agent
from core.claude_agent import run_claude_agent
from webui.models import ChatMessage


# ── helpers ──────────────────────────────────────────────────────────────────

def _json_body(request):
    try:
        return json.loads(request.body)
    except (json.JSONDecodeError, TypeError):
        return {}


def _require_login(request):
    if not request.user.is_authenticated:
        return JsonResponse({'ok': False, 'error': 'Not authenticated'}, status=401)
    return None


def _require_admin(request):
    if not request.user.is_authenticated:
        return JsonResponse({'ok': False, 'error': 'Not authenticated'}, status=401)
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({'ok': False, 'error': 'Admin access required'}, status=403)
    return None


# ── Auth views ────────────────────────────────────────────────────────────────

@csrf_exempt
def auth_me(request):
    if request.user.is_authenticated:
        return JsonResponse({
            'ok': True,
            'username': request.user.username,
            'is_admin': request.user.is_staff or request.user.is_superuser,
        })
    return JsonResponse({'ok': False}, status=401)


@csrf_exempt
def auth_login(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST only')
    body = _json_body(request)
    username = body.get('username', '').strip()
    password = body.get('password', '').strip()
    if not username or not password:
        return JsonResponse({'ok': False, 'error': 'Username and password required'}, status=400)
    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({'ok': False, 'error': 'Invalid credentials'}, status=401)
    login(request, user)
    return JsonResponse({
        'ok': True,
        'username': user.username,
        'is_admin': user.is_staff or user.is_superuser,
    })


@csrf_exempt
def auth_register(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST only')
    body = _json_body(request)
    username = body.get('username', '').strip()
    password = body.get('password', '').strip()
    if not username or not password:
        return JsonResponse({'ok': False, 'error': 'Username and password required'}, status=400)
    if len(password) < 6:
        return JsonResponse({'ok': False, 'error': 'Password must be at least 6 characters'}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({'ok': False, 'error': 'Username already taken'}, status=400)
    user = User.objects.create_user(username=username, password=password)
    login(request, user)
    return JsonResponse({'ok': True, 'username': user.username}, status=201)


@csrf_exempt
def auth_logout(request):
    logout(request)
    return JsonResponse({'ok': True})


# ── Stats view ────────────────────────────────────────────────────────────────

def stats_view(request):
    guard = _require_login(request)
    if guard:
        return guard
    from inventory.models import Product, Supplier, Order
    products = list(
        Product.objects.select_related('supplier').values(
            'name', 'sku', 'quantity', 'price', 'supplier__name'
        )
    )
    return JsonResponse({
        'product_count': len(products),
        'supplier_count': Supplier.objects.count(),
        'order_count': Order.objects.count(),
        'products': products,
    })


# ── Chat view ─────────────────────────────────────────────────────────────────

@csrf_exempt
def chat_view(request):
    if request.method == 'GET':
        return render(request, 'chat.html')
    if request.method == 'POST':
        guard = _require_login(request)
        if guard:
            return guard
        content_type = request.content_type or ""
        if "application/json" in content_type:
            try:
                body = json.loads(request.body)
                text = (body.get("message") or "").strip()
            except (json.JSONDecodeError, TypeError):
                return HttpResponseBadRequest("Invalid JSON")
        else:
            text = request.POST.get("message", "").strip()
        if not text:
            return HttpResponseBadRequest("Empty message")

        # Fetch last 49 prior messages for context, then save the current user message
        history = list(
            ChatMessage.objects.filter(user=request.user)
            .order_by('-timestamp')[:49]
        )
        history.reverse()

        ChatMessage.objects.create(user=request.user, role=ChatMessage.ROLE_USER, content=text)

        if os.environ.get("ANTHROPIC_API_KEY"):
            try:
                out = run_claude_agent(text, history=history)
            except Exception as exc:
                out = {'ok': False, 'error': str(exc), 'tool': None, 'args': {}}
        else:
            out = run_agent(text)

        if out.get('ok') and out.get('answer'):
            ChatMessage.objects.create(
                user=request.user, role=ChatMessage.ROLE_ASSISTANT, content=out['answer']
            )

        return JsonResponse(out)
    return HttpResponseBadRequest("Unsupported")


def chat_event(request):
    return JsonResponse({'status': 'ok'})


def chat_history_view(request):
    guard = _require_login(request)
    if guard:
        return guard
    messages = list(
        ChatMessage.objects.filter(user=request.user)
        .order_by('-timestamp')[:50]
    )
    messages.reverse()
    return JsonResponse({
        'ok': True,
        'messages': [
            {'role': m.role, 'content': m.content, 'timestamp': m.timestamp.isoformat()}
            for m in messages
        ],
    })


# ── CRUD: Products ────────────────────────────────────────────────────────────

@csrf_exempt
def products_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    from inventory.models import Product, Supplier

    if request.method == 'GET':
        rows = list(Product.objects.select_related('supplier').values(
            'id', 'name', 'sku', 'quantity', 'price', 'supplier__id', 'supplier__name'
        ))
        return JsonResponse({'ok': True, 'data': rows})

    if request.method == 'POST':
        body = _json_body(request)
        try:
            supplier = Supplier.objects.get(id=body['supplier_id'])
            product = Product.objects.create(
                name=body['name'],
                sku=body['sku'],
                quantity=int(body.get('quantity', 0)),
                price=body['price'],
                supplier=supplier,
            )
            return JsonResponse({'ok': True, 'id': product.id}, status=201)
        except Supplier.DoesNotExist:
            return JsonResponse({'ok': False, 'error': 'Supplier not found'}, status=404)
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    return HttpResponseBadRequest('Method not allowed')


@csrf_exempt
def product_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    from inventory.models import Product, Supplier

    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'ok': True, 'data': {
            'id': product.id, 'name': product.name, 'sku': product.sku,
            'quantity': product.quantity, 'price': str(product.price),
            'supplier_id': product.supplier_id,
        }})

    if request.method == 'PUT':
        body = _json_body(request)
        try:
            if 'supplier_id' in body:
                product.supplier = Supplier.objects.get(id=body['supplier_id'])
            if 'name' in body:
                product.name = body['name']
            if 'sku' in body:
                product.sku = body['sku']
            if 'quantity' in body:
                product.quantity = int(body['quantity'])
            if 'price' in body:
                product.price = body['price']
            product.save()
            return JsonResponse({'ok': True})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    if request.method == 'DELETE':
        try:
            product.delete()
            return JsonResponse({'ok': True})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    return HttpResponseBadRequest('Method not allowed')


# ── CRUD: Suppliers ───────────────────────────────────────────────────────────

@csrf_exempt
def suppliers_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    from inventory.models import Supplier

    if request.method == 'GET':
        rows = list(Supplier.objects.values('id', 'name', 'contact_email'))
        return JsonResponse({'ok': True, 'data': rows})

    if request.method == 'POST':
        body = _json_body(request)
        try:
            s = Supplier.objects.create(
                name=body['name'],
                contact_email=body.get('contact_email', ''),
            )
            return JsonResponse({'ok': True, 'id': s.id}, status=201)
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    return HttpResponseBadRequest('Method not allowed')


@csrf_exempt
def supplier_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    from inventory.models import Supplier

    try:
        supplier = Supplier.objects.get(pk=pk)
    except Supplier.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Not found'}, status=404)

    if request.method == 'PUT':
        body = _json_body(request)
        try:
            if 'name' in body:
                supplier.name = body['name']
            if 'contact_email' in body:
                supplier.contact_email = body['contact_email']
            supplier.save()
            return JsonResponse({'ok': True})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    if request.method == 'DELETE':
        try:
            supplier.delete()
            return JsonResponse({'ok': True})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    return HttpResponseBadRequest('Method not allowed')


# ── CRUD: Orders ──────────────────────────────────────────────────────────────

@csrf_exempt
def orders_list(request):
    guard = _require_admin(request)
    if guard:
        return guard
    from inventory.models import Order, Supplier

    if request.method == 'GET':
        rows = list(Order.objects.select_related('supplier').values(
            'id', 'order_number', 'order_date', 'supplier__id', 'supplier__name'
        ))
        return JsonResponse({'ok': True, 'data': rows})

    if request.method == 'POST':
        body = _json_body(request)
        try:
            supplier = Supplier.objects.get(id=body['supplier_id'])
            order = Order.objects.create(
                order_number=body['order_number'],
                order_date=body['order_date'],
                supplier=supplier,
            )
            return JsonResponse({'ok': True, 'id': order.id}, status=201)
        except Supplier.DoesNotExist:
            return JsonResponse({'ok': False, 'error': 'Supplier not found'}, status=404)
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    return HttpResponseBadRequest('Method not allowed')


@csrf_exempt
def order_detail(request, pk):
    guard = _require_admin(request)
    if guard:
        return guard
    from inventory.models import Order, Supplier

    try:
        order = Order.objects.get(pk=pk)
    except Order.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'Not found'}, status=404)

    if request.method == 'PUT':
        body = _json_body(request)
        try:
            if 'supplier_id' in body:
                order.supplier = Supplier.objects.get(id=body['supplier_id'])
            if 'order_number' in body:
                order.order_number = body['order_number']
            if 'order_date' in body:
                order.order_date = body['order_date']
            order.save()
            return JsonResponse({'ok': True})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    if request.method == 'DELETE':
        try:
            order.delete()
            return JsonResponse({'ok': True})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)

    return HttpResponseBadRequest('Method not allowed')


# ── User management (admin only) ──────────────────────────────────────────────

@csrf_exempt
def users_list(request):
    guard = _require_admin(request)
    if guard:
        return guard

    if request.method == 'GET':
        rows = list(
            User.objects.annotate(
                message_count=Count('chat_messages'),
                last_active=Max('chat_messages__timestamp'),
            ).values('id', 'username', 'is_staff', 'is_superuser', 'date_joined', 'message_count', 'last_active')
            .order_by('username')
        )
        for r in rows:
            r['is_admin'] = r['is_staff'] or r['is_superuser']
            r['date_joined'] = r['date_joined'].isoformat() if r['date_joined'] else None
            r['last_active'] = r['last_active'].isoformat() if r['last_active'] else None
        return JsonResponse({'ok': True, 'data': rows})

    if request.method == 'POST':
        body = _json_body(request)
        username = body.get('username', '').strip()
        password = body.get('password', '').strip()
        is_admin = bool(body.get('is_admin', False))
        if not username or not password:
            return JsonResponse({'ok': False, 'error': 'Username and password required'}, status=400)
        if len(password) < 6:
            return JsonResponse({'ok': False, 'error': 'Password must be at least 6 characters'}, status=400)
        if User.objects.filter(username=username).exists():
            return JsonResponse({'ok': False, 'error': 'Username already taken'}, status=400)
        user = User.objects.create_user(username=username, password=password, is_staff=is_admin)
        return JsonResponse({'ok': True, 'id': user.id}, status=201)

    return HttpResponseBadRequest('Method not allowed')


@csrf_exempt
def user_detail(request, user_id):
    guard = _require_admin(request)
    if guard:
        return guard

    try:
        target = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return JsonResponse({'ok': False, 'error': 'User not found'}, status=404)

    if request.method == 'GET':
        messages = list(
            ChatMessage.objects.filter(user=target)
            .order_by('-timestamp')[:50]
        )
        messages.reverse()
        return JsonResponse({
            'ok': True,
            'username': target.username,
            'messages': [
                {'role': m.role, 'content': m.content, 'timestamp': m.timestamp.isoformat()}
                for m in messages
            ],
        })

    if request.method == 'DELETE':
        if target == request.user:
            return JsonResponse({'ok': False, 'error': 'Cannot delete your own account'}, status=400)
        target.delete()
        return JsonResponse({'ok': True})

    return HttpResponseBadRequest('Method not allowed')
