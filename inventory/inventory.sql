DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS suppliers;

CREATE TABLE suppliers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT UNIQUE NOT NULL,
  email TEXT
);

CREATE TABLE products (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT UNIQUE NOT NULL,
  sku TEXT UNIQUE NOT NULL,
  quantity INTEGER DEFAULT 0,
  price REAL DEFAULT 0,
  supplier_id INTEGER REFERENCES suppliers(id)
);

INSERT INTO suppliers (name, email) VALUES
 ('Contoso', 'sales@contoso.test'),
 ('Fabrikam', 'hello@fabrikam.test'),
 ('Northwind', 'info@northwind.example'),
 ('AdventureWorks', 'contact@adventureworks.example');

INSERT INTO products (name, sku, quantity, price, supplier_id) VALUES
 ('Widget A', 'WID-A', 25, 9.99, 1),
 ('Widget B', 'WID-B', 5, 14.50, 1),
 ('Gadget X', 'GAD-X', 2, 49.95, 2),
 ('Gadget Y', 'GAD-Y', 50, 29.00, 2),
 ('Bolt Pack', 'BLT-P', 120, 1.25, 3),
 ('Screw Set', 'SCR-S', 200, 0.75, 3),
 ('Motor Unit', 'MTR-U', 3, 119.99, 4),
 ('Sensor Module', 'SNS-M', 7, 79.50, 4);
