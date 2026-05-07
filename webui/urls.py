from django.urls import path
from .views import (
    chat_view, chat_event, chat_history_view, stats_view,
    auth_me, auth_login, auth_logout, auth_register,
    products_list, product_detail,
    suppliers_list, supplier_detail,
    orders_list, order_detail,
    users_list, user_detail,
)

urlpatterns = [
    # Legacy Django template chat
    path('', chat_view, name='home'),
    path('chat', chat_view, name='chat'),
    path('chat/event', chat_event, name='chat_event'),

    # Stats
    path('api/stats', stats_view, name='stats'),

    # Auth
    path('api/auth/me', auth_me, name='auth_me'),
    path('api/auth/login', auth_login, name='auth_login'),
    path('api/auth/logout', auth_logout, name='auth_logout'),
    path('api/auth/register', auth_register, name='auth_register'),

    # Chat history
    path('api/chat/history', chat_history_view, name='chat_history'),

    # CRUD — Products
    path('api/products', products_list, name='products_list'),
    path('api/products/<int:pk>', product_detail, name='product_detail'),

    # CRUD — Suppliers
    path('api/suppliers', suppliers_list, name='suppliers_list'),
    path('api/suppliers/<int:pk>', supplier_detail, name='supplier_detail'),

    # CRUD — Orders
    path('api/orders', orders_list, name='orders_list'),
    path('api/orders/<int:pk>', order_detail, name='order_detail'),

    # User management (admin only)
    path('api/admin/users', users_list, name='users_list'),
    path('api/admin/users/<int:user_id>', user_detail, name='user_detail'),
]
