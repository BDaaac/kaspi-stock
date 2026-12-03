from datetime import datetime, timedelta, timezone
import orders_sync as o
now = datetime.now(timezone.utc)
d = o.http("POST", f"{o.OZON_API}/v3/posting/fbs/unfulfilled/list", o.ozon_headers(), {"dir": "DESC", "limit": 50, "offset": 0, "filter": {"cutoff_from": o.iso(now - timedelta(days=30)), "cutoff_to": o.iso(now + timedelta(days=30))}, "with": {}})
ps = (d.get("result") or {}).get("postings") or []
d2 = o.http("POST", f"{o.OZON_API}/v4/posting/fbs/list", o.ozon_headers(), {"sort_dir": "asc", "cursor": "", "limit": 100, "filter": {"since": o.iso(now - timedelta(days=5)), "to": o.iso(now)}, "with": {}})
r2 = d2.get("result") if isinstance(d2.get("result"), dict) else d2
ps += r2.get("postings") or []
seen = {}
for p in ps: seen[p["posting_number"]] = p
hist = o._hist_ozon(); ret = o._returned_numbers()
for p in sorted(seen.values(), key=lambda p: p.get("in_process_at") or "", reverse=True)[:5]:
    pn = p["posting_number"]; prev = hist.get(pn.split("-")[0], set()) - {pn}
    items = ", ".join(f"{x.get('offer_id')}×{x.get('quantity')}" for x in p.get("products") or [])
    print("P|", pn, p.get("in_process_at"), p.get("status"), "|", items, "| ранее заказов:", len(prev), sorted(prev), "| возвратов:", sorted(prev & ret))
