
from django.contrib import admin
from .models import Product, Supplier, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id','name','sku','quantity','price','supplier')
    search_fields = ('name','sku')

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('id','name','contact_email')
    search_fields = ('name',)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id','order_number','order_date','supplier')
    search_fields = ('order_number',)

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id','order','product','quantity','unit_price')
    search_fields = ('order__order_number','product__name')
