
# Inventory schema (simplified)

**Product**
- id (AutoField, PK)
- name (CharField, unique)
- sku (CharField, unique)
- quantity (IntegerField)
- price (DecimalField)
- supplier (FK -> Supplier)

**Supplier**
- id (AutoField, PK)
- name (CharField, unique)
- contact_email (CharField)

**Order**
- id (AutoField, PK)
- order_number (CharField, unique)
- order_date (DateField)
- supplier (FK -> Supplier)

**OrderItem**
- id (AutoField, PK)
- order (FK -> Order)
- product (FK -> Product)
- quantity (IntegerField)
- unit_price (DecimalField)
