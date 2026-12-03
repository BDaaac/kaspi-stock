from datetime import datetime, timedelta, timezone
import orders_sync as o
now = datetime.now(timezone.utc)
d = o.http("POST", f"{o.OZON_API}/v4/posting/fbs/list", o.ozon_headers(), {"sort_dir": "desc", "cursor": "", "limit": 5, "filter": {"since": o.iso(now - timedelta(days=14)), "to": o.iso(now)}, "with": {}})
res = d.get("result") if isinstance(d.get("result"), dict) else d
ps = sorted(res.get("postings") or [], key=lambda p: p.get("in_process_at") or "", reverse=True)[:3]
hist = o._hist_ozon(); ret = o._returned_numbers()
for p in ps:
    pn = p["posting_number"]; prev = hist.get(pn.split("-")[0], set()) - {pn}
    items = ", ".join(f"{x.get('offer_id')}×{x.get('quantity')}" for x in p.get("products") or [])
    print("P|", pn, p.get("in_process_at"), p.get("status"), "|", items, "| ранее заказов:", len(prev), sorted(prev), "| возвратов:", sorted(prev & ret))
    co = o.ms_existing(f"ozon-{pn}")
    if co: print("   МС:", co.get("name"), "| пометка:", "ранее" in (co.get("description") or ""))
