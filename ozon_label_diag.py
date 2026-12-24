"""Диагностика начислений одного отправления Ozon (только чтение, без данных покупателя)."""
import os, json
import orders_sync as o
H = o.ozon_headers(); pns = [os.environ["PN"], "51221685-0541-1", "07735573-0352-1"]
for path, body in (("/v1/finance/accrual/postings", {"posting_numbers": pns}), ("/v1/finance/accrual/types", {})):
    try: print("A|", path, json.dumps(o.http("POST", o.OZON_API + path, H, body), ensure_ascii=False)[:9000])
    except Exception as e: print("X|", path, str(e)[:300])
