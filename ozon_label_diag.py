"""Диагностика одного отправления Ozon (только чтение, без данных покупателя)."""
import os
import orders_sync as o
pn = os.environ["PN"]; pre = pn.rsplit("-", 1)[0]
H = o.ozon_headers()
def show(p):
    print("P|", p.get("posting_number"), "|", p.get("status"), "/", p.get("substatus"), "| создан", p.get("in_process_at"), "| отгрузка", p.get("shipment_date"), "| доставлен", p.get("delivering_date"),
          "|", [(x.get("offer_id"), x.get("quantity"), x.get("price")) for x in p.get("products") or []],
          "| отмена", {k: v for k, v in (p.get("cancellation") or {}).items() if k in ("cancel_reason", "cancellation_type", "cancelled_after_ship")},
          "| parent", p.get("parent_posting_number"), "| related", p.get("related_postings"))
try:
    show(o.http("POST", o.OZON_API + "/v3/posting/fbs/get", H, {"posting_number": pn, "with": {"related_postings": True}})["result"])
except Exception as e: print("get:", str(e)[:200])
buyer = pn.split("-")[0]
for n in sorted(o._hist_ozon().get(buyer, [])):
    if n == pn: continue
    try: show(o.http("POST", o.OZON_API + "/v3/posting/fbs/get", H, {"posting_number": n, "with": {}})["result"])
    except Exception as e: print("get", n, str(e)[:150])
for x in o.ozon_returns_all():
    if (x.get("posting_number") or "").split("-")[0] == buyer or buyer in str(x.get("order_number") or ""):
        v = x.get("visual") or {}; pr = x.get("product") or {}; lg = x.get("logistic") or {}
        print("R|", x.get("id"), "|", x.get("posting_number"), "|", x.get("type"), x.get("schema"), "|", (v.get("status") or {}).get("sys_name"), "/", (v.get("status") or {}).get("display_name"), v.get("change_moment"),
              "|", pr.get("offer_id"), "x", pr.get("quantity"), "|", x.get("return_reason_name"), "| logistic", lg, "| place", (x.get("place") or {}).get("name"), "| target", (x.get("target_place") or {}).get("name"), "| comp", x.get("compensation_status"))
