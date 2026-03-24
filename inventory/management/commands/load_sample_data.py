
from django.core.management.base import BaseCommand
from inventory.models import Supplier, Product, Order, OrderItem
from datetime import date

class Command(BaseCommand):
    help = 'Load sample inventory data'

    def handle(self, *args, **options):
        Supplier.objects.all().delete()
        Product.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()

        contoso = Supplier.objects.create(name='Contoso', contact_email='sales@contoso.test')
        fabrikam = Supplier.objects.create(name='Fabrikam', contact_email='hello@fabrikam.test')

        wA = Product.objects.create(name='Widget A', sku='WID-A', quantity=25, price=9.99, supplier=contoso)
        wB = Product.objects.create(name='Widget B', sku='WID-B', quantity=5, price=14.50, supplier=contoso)
        gX = Product.objects.create(name='Gadget X', sku='GAD-X', quantity=2, price=49.95, supplier=fabrikam)
        gY = Product.objects.create(name='Gadget Y', sku='GAD-Y', quantity=50, price=29.00, supplier=fabrikam)

        o1 = Order.objects.create(order_number='SO-1001', order_date=date(2025,1,15), supplier=contoso)
        o2 = Order.objects.create(order_number='SO-1002', order_date=date(2025,3,22), supplier=fabrikam)

        OrderItem.objects.create(order=o1, product=wA, quantity=10, unit_price=9.50)
        OrderItem.objects.create(order=o1, product=wB, quantity=3, unit_price=14.00)
        OrderItem.objects.create(order=o2, product=gX, quantity=1, unit_price=49.95)

        self.stdout.write(self.style.SUCCESS('Sample data loaded.'))
