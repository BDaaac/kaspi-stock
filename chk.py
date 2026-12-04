import orders_sync as o
H = o.ms_headers()
rows = [x for x in o.ozon_returns_all() if ((x.get("visual") or {}).get("status") or {}).get("sys_name") == "ReceivedBySeller"
        and ((x.get("visual") or {}).get("change_moment") or "") >= "2026-12-02T19:00"]
by = {}
for x in rows:
    pr = x.get("product") or {}
    g = by.setdefault(x["posting_number"], {"items": {}, "when": (x.get("visual") or {}).get("change_moment", "")[:16], "why": x.get("return_reason_name")})
    g["items"][pr.get("offer_id")] = g["items"].get(pr.get("offer_id"), 0) + int(pr.get("quantity") or 1)
for pn, g in sorted(by.items()):
    print("R|", pn, "|", g["items"], "|", g["when"], "|", g["why"])
    dms = o.ms_order_demands(f"ozon-{pn}", pn)
    if not dms: print("   МС: отгрузки нет"); continue
    for m in dms:
        d = o.http("GET", m["href"], H)
        for r in d.get("returns") or []:
            s = o.http("GET", r["meta"]["href"], H)
            print("   МС: возврат", s.get("name"), s.get("created", "")[:16], s.get("sum", 0) / 100, "провед." if s.get("applicable") else "черн.", "| ИИ" if "ИИ" in (s.get("description") or "") else "| вручную")
        if not d.get("returns"): print("   МС: отгрузка", d.get("name"), "→ возврата НЕТ")
    co = o.ms_existing(f"ozon-{pn}")
    if co and co.get("state"):
        print("   статус заказа:", o.http("GET", co["state"]["meta"]["href"], H).get("name"))
print("всего:", len(by))
