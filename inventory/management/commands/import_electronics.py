"""
Management command to import electronics_wide_data.csv into the database.

Usage:
    python manage.py import_electronics
    python manage.py import_electronics --file path/to/other.csv
    python manage.py import_electronics --clear
"""

import csv
import os
from decimal import Decimal, InvalidOperation

from django.core.management.base import BaseCommand
from django.db import transaction

from inventory.models import Order, OrderItem, Product, ProductSpec, Supplier

# Columns pulled out of specs and stored as dedicated fields
DEDICATED_FIELDS = {
    "brand", "sub_category", "region", "payment_method",
    "transaction_date", "units_sold", "total_revenue",
}

# CSV columns that map to the base Product / Order models
BASE_FIELDS = {
    "transaction_id", "date", "product_name", "product_category",
    "units_sold", "unit_price", "total_revenue", "region", "payment_method",
}


def safe_decimal(value, default="0.00"):
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return Decimal(default)


def safe_int(value, default=0):
    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return default


class Command(BaseCommand):
    help = "Import electronics_wide_data.csv into Supplier, Product, ProductSpec, Order, OrderItem tables"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            default="electronics_wide_data.csv",
            help="Path to the CSV file (default: electronics_wide_data.csv)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing electronics data before importing",
        )

    def handle(self, *args, **options):
        csv_path = options["file"]
        if not os.path.isabs(csv_path):
            # Resolve relative to project root (BASE_DIR)
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(
                os.path.dirname(os.path.abspath(__file__)))))
            csv_path = os.path.join(base_dir, csv_path)

        if not os.path.exists(csv_path):
            self.stderr.write(self.style.ERROR(f"File not found: {csv_path}"))
            return

        if options["clear"]:
            self.stdout.write("Clearing existing electronics data...")
            ProductSpec.objects.all().delete()
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Product.objects.all().delete()
            Supplier.objects.all().delete()
            self.stdout.write(self.style.WARNING("Cleared."))

        self.stdout.write(f"Reading: {csv_path}")

        created_products = 0
        created_orders = 0
        skipped = 0

        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        self.stdout.write(f"Total rows: {len(rows)}  |  Columns: {len(reader.fieldnames)}")

        with transaction.atomic():
            for idx, row in enumerate(rows, start=1):
                product_name = row.get("product_name", "").strip()
                sku          = row.get("sku", f"SKU-{idx:05d}").strip()
                unit_price   = safe_decimal(row.get("unit_price", "0"))
                units_sold   = safe_int(row.get("units_sold", "1"))
                total_rev    = safe_decimal(row.get("total_revenue", "0"))
                brand        = row.get("brand", "Unknown").strip()
                region       = row.get("region", "").strip()
                pay_method   = row.get("payment_method", "").strip()
                txn_date     = row.get("date", "").strip()
                txn_id       = row.get("transaction_id", f"TXN{idx:05d}").strip()
                sub_cat      = row.get("sub_category", "").strip()

                if not product_name:
                    skipped += 1
                    continue

                # ── Supplier (brand → supplier) ───────────────────────────
                supplier, _ = Supplier.objects.get_or_create(
                    name=brand,
                    defaults={"contact_email": f"support@{brand.lower().replace(' ', '')}.com"},
                )

                # ── Product (look up by name; update quantity/price) ──────
                product, prod_created = Product.objects.get_or_create(
                    name=product_name,
                    defaults={
                        "sku":      sku,
                        "price":    unit_price,
                        "quantity": units_sold,
                        "supplier": supplier,
                    },
                )
                if not prod_created:
                    # accumulate quantity for duplicate product rows
                    Product.objects.filter(pk=product.pk).update(
                        quantity=product.quantity + units_sold
                    )
                    product.refresh_from_db()
                else:
                    created_products += 1

                # ── ProductSpec (all 1000+ columns as JSON) ───────────────
                spec_data = {
                    k: v for k, v in row.items()
                    if k not in BASE_FIELDS and k != "sku"
                }
                ProductSpec.objects.update_or_create(
                    product=product,
                    defaults={
                        "brand":            brand,
                        "sub_category":     sub_cat,
                        "region":           region,
                        "payment_method":   pay_method,
                        "transaction_date": txn_date,
                        "units_sold":       units_sold,
                        "total_revenue":    total_rev,
                        "specs":            spec_data,
                    },
                )

                # ── Order ─────────────────────────────────────────────────
                order_date = txn_date if txn_date else "2024-01-01"
                try:
                    from datetime import datetime
                    # handle multiple date formats
                    for fmt in ("%Y-%m-%d", "%d-%m-%y", "%d/%m/%Y", "%m/%d/%Y"):
                        try:
                            order_date = datetime.strptime(txn_date, fmt).strftime("%Y-%m-%d")
                            break
                        except ValueError:
                            continue
                except Exception:
                    order_date = "2024-01-01"

                order, ord_created = Order.objects.get_or_create(
                    order_number=txn_id,
                    defaults={
                        "order_date": order_date,
                        "supplier":   supplier,
                    },
                )
                if ord_created:
                    created_orders += 1

                # ── OrderItem ─────────────────────────────────────────────
                OrderItem.objects.get_or_create(
                    order=order,
                    product=product,
                    defaults={
                        "quantity":   units_sold,
                        "unit_price": unit_price,
                    },
                )

                if idx % 20 == 0:
                    self.stdout.write(f"  Processed {idx}/{len(rows)}...")

        self.stdout.write(self.style.SUCCESS(
            f"\nImport complete!\n"
            f"  Products created : {created_products}\n"
            f"  Orders created   : {created_orders}\n"
            f"  Rows skipped     : {skipped}\n"
            f"  Total rows       : {len(rows)}"
        ))
