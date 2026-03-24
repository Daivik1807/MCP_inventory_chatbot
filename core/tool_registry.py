
from typing import Any, Dict, List
from inventory.models import Product, Supplier, Order, OrderItem
from django.db.models import F
from datetime import date

class ToolError(Exception):
    pass

class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, name, func, schema: Dict[str, Any] = None, description: str = ''):
        self.tools[name] = {'func': func, 'schema': schema or {}, 'description': description}

    def call(self, name, **kwargs):
        if name not in self.tools:
            raise ToolError(f'Unknown tool: {name}')
        return self.tools[name]['func'](**kwargs)

registry = ToolRegistry()

# ---- Tools ----
def list_products():
    qs = Product.objects.select_related('supplier').all().order_by('name')
    return [{
        'id': p.id, 'name': p.name, 'sku': p.sku, 'quantity': p.quantity, 'price': float(p.price),
        'supplier': p.supplier.name
    } for p in qs]

def show_product(name_or_sku: str):
    try:
        p = Product.objects.select_related('supplier').get(name__iexact=name_or_sku)
    except Product.DoesNotExist:
        try:
            p = Product.objects.select_related('supplier').get(sku__iexact=name_or_sku)
        except Product.DoesNotExist:
            return {'error': f'Product not found: {name_or_sku}'}
    return {
        'id': p.id, 'name': p.name, 'sku': p.sku, 'quantity': p.quantity, 'price': float(p.price),
        'supplier': p.supplier.name
    }

def low_stock(threshold: int = 10):
    qs = Product.objects.filter(quantity__lte=threshold).order_by('quantity')
    return [{'name': p.name, 'sku': p.sku, 'quantity': p.quantity} for p in qs]

def supplier_info(name: str):
    try:
        s = Supplier.objects.get(name__iexact=name)
    except Supplier.DoesNotExist:
        return {'error': f'Supplier not found: {name}'}
    return {'name': s.name, 'contact_email': s.contact_email}

def orders_between(start: str, end: str):
    qs = Order.objects.select_related('supplier').filter(order_date__range=[start, end]).order_by('order_date')
    rows = []
    for o in qs:
        rows.append({'order_number': o.order_number, 'order_date': o.order_date.isoformat(), 'supplier': o.supplier.name})
    return rows

# Register tools (MCP-style schemas for reference)
registry.register('list_products', list_products, description='List all products with supplier and stock.')
registry.register('show_product', show_product, schema={'name_or_sku':'string'}, description='Show a single product by name or SKU.')
registry.register('low_stock', low_stock, schema={'threshold':'int'}, description='List products with quantity <= threshold.')
registry.register('supplier_info', supplier_info, schema={'name':'string'}, description='Get supplier contact info.')
registry.register('orders_between', orders_between, schema={'start':'YYYY-MM-DD','end':'YYYY-MM-DD'}, description='List orders placed between start and end dates.')
