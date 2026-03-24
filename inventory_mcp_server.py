# inventory_mcp_server.py
# A minimal MCP stdio server with tools defined via @mcp.tool(), backed by SQLite

import json
import os
from typing import Dict, Any

from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Numeric
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# --- MCP SDK ---
from mcp.server.fastmcp import FastMCP

# Create ONE FastMCP instance
mcp = FastMCP("inventory_mcp")

DB_PATH = os.path.join(os.path.dirname(__file__), "inventory.db")
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()

# -------------------------
# Schema (2 tables)
# -------------------------
class Supplier(Base):
    __tablename__ = "suppliers"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, nullable=True)
    products = relationship("Product", back_populates="supplier")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False, index=True)
    sku = Column(String, unique=True, nullable=False, index=True)
    quantity = Column(Integer, default=0)
    price = Column(Numeric(10, 2), default=0)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"))
    supplier = relationship(Supplier, back_populates="products")

def init_db():
    """Create tables and seed basic data if empty."""
    Base.metadata.create_all(engine)
    with SessionLocal() as s:
        if s.query(Supplier).count() == 0:
            contoso = Supplier(name="Contoso", email="sales@contoso.test")
            fabrikam = Supplier(name="Fabrikam", email="hello@fabrikam.test")
            s.add_all([contoso, fabrikam])
            s.flush()
            s.add_all([
                Product(name="Widget A", sku="WID-A", quantity=25, price=9.99, supplier_id=contoso.id),
                Product(name="Widget B", sku="WID-B", quantity=5,  price=14.50, supplier_id=contoso.id),
                Product(name="Gadget X", sku="GAD-X", quantity=2,  price=49.95, supplier_id=fabrikam.id),
                Product(name="Gadget Y", sku="GAD-Y", quantity=50, price=29.00, supplier_id=fabrikam.id),
            ])
            s.commit()

def serialize_product(p: Product) -> Dict[str, Any]:
    return {
        "id": p.id,
        "name": p.name,
        "sku": p.sku,
        "quantity": p.quantity,
        "price": float(p.price),
        "supplier": p.supplier.name if p.supplier else None,
    }

def serialize_supplier(sup: Supplier) -> Dict[str, Any]:
    return {
        "id": sup.id,
        "name": sup.name,
        "email": sup.email,
        "product_count": len(sup.products),
    }

# -----------------------------------------------------
# MCP tools (use @mcp.tool() with parentheses)
# -----------------------------------------------------
@mcp.tool()
def list_products() -> str:
    """List all products with quantity, price, supplier. Returns JSON array."""
    with SessionLocal() as s:
        rows = s.query(Product).join(Supplier, isouter=True).order_by(Product.name).all()
        return json.dumps([serialize_product(p) for p in rows])

@mcp.tool()
def get_product(name_or_sku: str) -> str:
    """Get a single product by name or SKU. Returns JSON object or {"error": "..."}."""
    with SessionLocal() as s:
        p = (
            s.query(Product).join(Supplier, isouter=True)
            .filter((Product.name.ilike(name_or_sku)) | (Product.sku.ilike(name_or_sku)))
            .first()
        )
        if not p:
            return json.dumps({"error": f"Product not found: {name_or_sku}"})
        return json.dumps(serialize_product(p))

@mcp.tool()
def low_stock(threshold: int = 10) -> str:
    """List products with quantity <= threshold. Returns JSON array."""
    with SessionLocal() as s:
        rows = (
            s.query(Product)
            .filter(Product.quantity <= threshold)
            .order_by(Product.quantity.asc())
            .all()
        )
        return json.dumps([{"name": p.name, "sku": p.sku, "quantity": p.quantity} for p in rows])

@mcp.tool()
def list_suppliers() -> str:
    """List all suppliers with product counts. Returns JSON array."""
    with SessionLocal() as s:
        rows = s.query(Supplier).order_by(Supplier.name).all()
        return json.dumps([serialize_supplier(x) for x in rows])

@mcp.tool()
def supplier_products(supplier_name: str) -> str:
    """List products for a given supplier. Returns JSON array or {"error": "..."}."""
    with SessionLocal() as s:
        sup = s.query(Supplier).filter(Supplier.name.ilike(supplier_name)).first()
        if not sup:
            return json.dumps({"error": f"Supplier not found: {supplier_name}"})
        return json.dumps([serialize_product(p) for p in sup.products])

if __name__ == "__main__":
    init_db()
    mcp.run()  # Run as an MCP stdio server
