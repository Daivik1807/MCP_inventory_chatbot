
import os
import json
from typing import Dict, Any

USE_NLP = os.environ.get('USE_NLP','0') == '1'

PROMPT = """
You are a planner that converts user requests into a single JSON tool call for an inventory database.
Tools:
1) list_products()
2) show_product(name_or_sku: string)
3) low_stock(threshold: int)
4) supplier_info(name: string)
5) orders_between(start: YYYY-MM-DD, end: YYYY-MM-DD)

Return ONLY a compact JSON object: {"tool": "<name>", "args": {...}}
Examples:
User: list products
-> {"tool":"list_products","args":{}}

User: show product Widget A
-> {"tool":"show_product","args":{"name_or_sku":"Widget A"}}

User: low stock under 5
-> {"tool":"low_stock","args":{"threshold":5}}

User: supplier contoso
-> {"tool":"supplier_info","args":{"name":"contoso"}}

User: orders between 2025-01-01 and 2025-03-31
-> {"tool":"orders_between","args":{"start":"2025-01-01","end":"2025-03-31"}}
"""

def plan_with_hf(user_text: str) -> Dict[str, Any]:
    if not USE_NLP:
        return {}
    try:
        from transformers import pipeline
        pipe = pipeline('text2text-generation', model='google/flan-t5-small')
        q = PROMPT + "\nUser: " + user_text + "\n->"
        out = pipe(q, max_length=128)[0]['generated_text'].strip()
        # Try to load JSON
        start = out.find('{')
        if start >= 0:
            out = out[start:]
        plan = json.loads(out)
        if isinstance(plan, dict) and 'tool' in plan:
            return plan
        return {}
    except Exception as e:
        # Fallback silently if model unavailable
        return {}
