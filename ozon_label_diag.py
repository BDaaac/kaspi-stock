"""Диагностика начислений одного отправления Ozon (только чтение, без данных покупателя)."""
import os, json
from datetime import datetime, timedelta, timezone
import orders_sync as o
pn = os.environ["PN"]; H = o.ozon_headers()
def call(path, body):
    try: return o.http("POST", o.OZON_API + path, H, body)
    except Exception as e: print("X|", path, str(e)[:250]); return {}
def fin(n):
    r = (call("/v3/posting/fbs/get", {"posting_number": n, "with": {"financial_data": True}}).get("result") or {})
    print("P|", n, r.get("status"), "|", [(x.get("offer_id"), x.get("quantity"), x.get("price")) for x in r.get("products") or []])
    for x in (r.get("financial_data") or {}).get("products") or []:
        print("F|", n, json.dumps({k: x.get(k) for k in ("price", "old_price", "customer_price", "total_discount_value", "total_discount_percent", "actions", "commission_amount", "commission_percent", "payout", "quantity", "currency_code")}, ensure_ascii=False))
    now = datetime.now(timezone.utc)
    t = call("/v3/finance/transaction/list", {"filter": {"date": {"from": o.iso(now - timedelta(days=29)), "to": o.iso(now)}, "operation_type": [], "posting_number": n, "transaction_type": "all"}, "page": 1, "page_size": 100})
    for x in (t.get("result") or {}).get("operations") or []:
        print("T|", n, x.get("operation_date"), x.get("operation_type_name"), "| accruals", x.get("accruals_for_sale"), "| комиссия", x.get("sale_commission"), "| итог", x.get("amount"), "|", [(i.get("name"), i.get("sku")) for i in x.get("items") or []], [(s.get("name"), s.get("price")) for s in x.get("services") or []])
fin(pn)
now = datetime.now(timezone.utc); cur = ""; seen = []
for _ in range(30):
    d = call("/v4/posting/fbs/list", {"sort_dir": "desc", "cursor": cur, "limit": 100, "filter": {"since": o.iso(now - timedelta(days=28)), "to": o.iso(now)}, "with": {}})
    res = d.get("result") if isinstance(d.get("result"), dict) else d
    for p in res.get("postings") or []:
        if p["posting_number"] != pn and p.get("status") == "delivered" and any(str(x.get("offer_id")).startswith("0DM06") for x in p.get("products") or []): seen.append(p["posting_number"])
    if not res.get("has_next"): break
    cur = res.get("cursor") or ""
for n in seen[:5]: fin(n)
