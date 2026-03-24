
from django.db import models

class Supplier(models.Model):
    name = models.CharField(max_length=255, unique=True)
    contact_email = models.CharField(max_length=255, blank=True, default='')

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=255, unique=True)
    sku = models.CharField(max_length=100, unique=True)
    quantity = models.IntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='products')

    def __str__(self):
        return f"{self.name} ({self.sku})"

class Order(models.Model):
    order_number = models.CharField(max_length=100, unique=True)
    order_date = models.DateField()
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='orders')

    def __str__(self):
        return self.order_number

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.order.order_number} - {self.product.name}"


class ProductSpec(models.Model):
    """Stores the 1000+ electronics spec columns as JSON for a Product."""
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='spec')
    sub_category = models.CharField(max_length=100, blank=True, default='')
    brand = models.CharField(max_length=100, blank=True, default='')
    region = models.CharField(max_length=100, blank=True, default='')
    payment_method = models.CharField(max_length=100, blank=True, default='')
    transaction_date = models.CharField(max_length=50, blank=True, default='')
    units_sold = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    specs = models.JSONField(default=dict)  # stores all 1000+ spec columns

    def __str__(self):
        return f"Spec({self.product.name})"
