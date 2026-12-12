"""Three autonomous repair strategies.

Each agent follows inspect -> plan -> act -> verify and returns an audit trail.
They are deterministic by design: the hackathon demo is reproducible and needs
no model API key. A model planner can be added later without changing the
Archil execution or judging layers.
"""
from __future__ import annotations
import re
from datetime import datetime

AGENTS = ("conservative", "fuzzy", "schema-first")
STATUS = {"shiped": "shipped", "shipped": "shipped", "pending": "pending", "delivered": "delivered"}
PRIORITY = {"hi": "high", "high": "high", "urgent": "high", "med": "medium", "normal": "medium", "medium": "medium", "low": "low"}

def _date(value, flexible):
    formats = ["%Y-%m-%d"] + (["%d/%m/%Y", "%Y/%m/%d", "%b %d, %Y"] if flexible else [])
    for fmt in formats:
        try: return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError: pass
    raise ValueError(f"bad date {value!r}")

def _amount(value, rates, flexible):
    text = value.strip().replace(",", "")
    symbols = {"$": "USD", "€": "EUR", "£": "GBP"}
    currency = next((v for k, v in symbols.items() if k in text), None)
    if currency is None:
        m = re.search(r"\b(USD|EUR|GBP|CNY)\b", text)
        currency = m.group(1) if m else None
    if currency is None or (not flexible and currency != "USD"):
        raise ValueError(f"unsupported amount {value!r}")
    number = float(re.search(r"\d+(?:\.\d+)?", text).group())
    if text.lstrip().startswith("-"): number = -number
    return round(number * rates[currency], 2)

def run_agent(name, task):
    if name not in AGENTS: raise ValueError(name)
    flexible = name != "conservative"
    audit = [f"inspect: {len(task['rows'])} rows", f"plan: {name} repair policy"]
    rows = task["rows"]
    if name == "schema-first":
        latest = {}
        for row in rows:
            if row["id"] not in latest or row["updated_at"] > latest[row["id"]]["updated_at"]:
                latest[row["id"]] = row
        rows = list(latest.values()); audit.append("act: deduplicated by latest updated_at")
    records, rejected, seen = [], [], set()
    for row in rows:
        if row["id"] in seen: continue
        seen.add(row["id"])
        try:
            status = STATUS.get(row["status"].strip().lower()) if flexible else row["status"].strip().lower()
            if status not in {"pending", "shipped", "delivered"}: raise ValueError("bad status")
            rec = {
                "id": row["id"], "customer": " ".join(row["customer"].split()),
                "email": row["email"].strip().lower(),
                "city": task["city_aliases"].get(row["city"], row["city"]) if flexible else row["city"],
                "date": _date(row["date"], flexible),
                "amount_usd": _amount(row["amount"], task["rates_to_usd"], flexible),
                "status": status,
                "priority": PRIORITY.get(row["priority"].lower(), row["priority"].lower()) if flexible else row["priority"].lower(),
            }
            if name == "schema-first":
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", rec["email"]): raise ValueError("bad email")
                if rec["amount_usd"] <= 0: raise ValueError("non-positive amount")
            records.append(rec)
        except Exception as exc:
            rejected.append(row["id"]); audit.append(f"verify: rejected {row['id']}: {exc}")
    records.sort(key=lambda r: r["id"]); rejected.sort()
    audit.append(f"verify: {len(records)} records, {len(rejected)} rejected")
    return {"agent": name, "records": records, "rejected": rejected, "audit": audit}
