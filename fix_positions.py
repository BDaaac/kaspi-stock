"""Разово: фактическая цена Ozon в одной отгрузке и её заказе (подтверждено Ермеком 24.12.2026)."""
import orders_sync as s
EXT, NUM = "ozon-57162610-0631-12", "57162610-0631-12"
OLD, NEW, QTY = 126650, 85143, 4
H = s.ms_headers()
o = s.http("GET", s.ms_existing(EXT)["meta"]["href"], H)
dms = o.get("demands") or []
assert len(dms) == 1, "отгрузок не одна"
d = s.http("GET", dms[0]["meta"]["href"], H)
assert o["name"] == "01853" and d["name"] == "01053", (o["name"], d["name"])
todo = []
for doc in (d, o):
    assert NUM in (doc.get("description") or "")
    pos = s.http("GET", doc["meta"]["href"] + "/positions?limit=100", H)["rows"]
    assert len(pos) == 1 and pos[0]["quantity"] == QTY and pos[0]["price"] == OLD and not pos[0].get("discount"), pos
    todo.append((doc, pos[0]))
notes = {d["id"]: "\n\nСтоимость продавца - 5066\nСкидка - 1660,28\nЦены приведены к Ozon — сделано ИИ (Claude), 24.12.2026",
         o["id"]: "\nЦены приведены к Ozon (отгрузка № 01053) — сделано ИИ (Claude), 24.12.2026"}
for doc, p in todo:
    s.http("PUT", p["meta"]["href"], H, {"price": NEW})
    s.http("PUT", doc["meta"]["href"], H, {"description": doc["description"] + notes[doc["id"]]})
    a = s.http("GET", doc["meta"]["href"], H)
    print("DONE|", doc["name"], doc["sum"] / 100, "->", a["sum"] / 100, "| оплачено", a.get("payedSum", 0) / 100)
