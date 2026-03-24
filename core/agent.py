
import re
from typing import Dict, Any
from .tool_registry import registry
from .utils import extract_threshold, extract_dates
from .hf_model import plan_with_hf
from .answer import build_answer

def route_with_rules(text: str) -> Dict[str, Any]:
    t = text.lower().strip()
    if 'list' in t and 'product' in t:
        return {'tool':'list_products','args':{}}
    if 'low stock' in t or 'below' in t or 'under' in t:
        th = extract_threshold(text, 10)
        return {'tool':'low_stock','args':{'threshold': th}}
    m = re.search(r'(?:show|product)\s+([\w\-\s]+)$', text, re.I)
    if m and 'orders' not in t and 'supplier' not in t:
        return {'tool':'show_product','args':{'name_or_sku': m.group(1).strip()}}
    if 'supplier' in t:
        m2 = re.search(r'supplier\s+([\w\-\s]+)', text, re.I)
        if m2:
            return {'tool':'supplier_info','args':{'name': m2.group(1).strip()}}
    if 'order' in t and ('between' in t or 'from' in t):
        s,e = extract_dates(text)
        if s and e:
            return {'tool':'orders_between','args':{'start': s, 'end': e}}
    return {'tool': 'list_products', 'args': {}}

def run_agent(text: str) -> Dict[str, Any]:
    # Try HF model first (if enabled), else rules
    plan = plan_with_hf(text)
    if not plan:
        plan = route_with_rules(text)
    tool = plan.get('tool')
    args = plan.get('args', {})
    try:
        result = registry.call(tool, **args)
        answer = build_answer(tool, args, result)
        return {'ok': True, 'answer': answer, 'tool': tool, 'args': args, 'result': result}
    except Exception as e:
        return {'ok': False, 'error': str(e), 'tool': tool, 'args': args}
