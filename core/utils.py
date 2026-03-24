
import re
from dateutil.parser import parse as parse_date

def extract_threshold(prompt: str, default: int = 10) -> int:
    m = re.search(r'(?:under|below|less than|<=?)\s*(\d+)', prompt, re.I)
    if m:
        return int(m.group(1))
    m2 = re.search(r'(\d+)\s*(?:or less|and below)', prompt, re.I)
    if m2:
        return int(m2.group(1))
    return default

def extract_dates(prompt: str):
    # Find two dates in the prompt; return (start, end) or (None,None)
    dates = re.findall(r'(\d{4}-\d{2}-\d{2})', prompt)
    if len(dates) >= 2:
        return dates[0], dates[1]
    # Try natural-ish dates
    try:
        parts = re.split(r'between|from|to|-|and', prompt, flags=re.I)
        found = []
        for p in parts:
            p = p.strip()
            if not p:
                continue
            try:
                d = parse_date(p, fuzzy=True)
                found.append(d.date().isoformat())
            except Exception:
                pass
        if len(found) >= 2:
            return found[0], found[1]
    except Exception:
        pass
    return None, None
