from __future__ import annotations

from typing import Any, Dict, List


def _money(v: Any) -> str:
    try:
        return f"${float(v):,.2f}"
    except Exception:
        return str(v)


def build_answer(tool: str, args: Dict[str, Any], result: Any) -> str:
    """
    Convert a tool result (DB-backed) into a friendly, user-facing answer.
    Keep it concise; the frontend can still show raw details if needed.
    """
    if tool == "list_products":
        rows: List[Dict[str, Any]] = result or []
        if not rows:
            return "I couldn't find any products in the database."
        if len(rows) == 1:
            p = rows[0]
            return (
                f"Found 1 product: {p.get('name')} (SKU {p.get('sku')}) — "
                f"{p.get('quantity')} in stock, price {_money(p.get('price'))}."
            )
        return f"Found {len(rows)} products. Here are the details:"

    if tool == "show_product":
        if isinstance(result, dict) and result.get("error"):
            return str(result["error"])
        if isinstance(result, dict):
            return (
                f"{result.get('name')} (SKU {result.get('sku')}) has {result.get('quantity')} in stock "
                f"at {_money(result.get('price'))}. Supplier: {result.get('supplier')}."
            )
        return "I couldn't retrieve that product from the database."

    if tool == "low_stock":
        threshold = args.get("threshold")
        rows: List[Dict[str, Any]] = result or []
        if not rows:
            return f"No products are at or below the low-stock threshold ({threshold})."
        if len(rows) == 1:
            p = rows[0]
            return f"1 product is low on stock (≤ {threshold}): {p.get('name')} (SKU {p.get('sku')}) — {p.get('quantity')} left."
        return f"{len(rows)} products are low on stock (≤ {threshold})."

    if tool == "supplier_info":
        if isinstance(result, dict) and result.get("error"):
            return str(result["error"])
        if isinstance(result, dict):
            email = result.get("contact_email") or "(no email on file)"
            return f"Supplier {result.get('name')} contact email: {email}."
        return "I couldn't retrieve that supplier from the database."

    if tool == "orders_between":
        start = args.get("start")
        end = args.get("end")
        rows: List[Dict[str, Any]] = result or []
        if not rows:
            return f"No orders found between {start} and {end}."
        if len(rows) == 1:
            o = rows[0]
            return f"Found 1 order between {start} and {end}: {o.get('order_number')} on {o.get('order_date')} from {o.get('supplier')}."
        return f"Found {len(rows)} orders between {start} and {end}."

    # Fallback
    return "Here’s what I found in the database."

