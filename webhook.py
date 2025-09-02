
from fastapi import FastAPI, Request
from risk_sizer import compute_qty, opposite_side
from dhan_client import DhanClient

app = FastAPI()
dhan = DhanClient()

@app.post("/tv")
async def tv_handler(req: Request):
    payload = await req.json()
    symbol = payload.get("symbol")
    side = str(payload.get("side", "BUY")).upper()
    entry = float(payload.get("entry"))
    sl = float(payload.get("sl"))
    capital = float(payload.get("capital"))
    risk_pct = float(payload.get("risk_pct"))
    multiplier = int(payload.get("multiplier", 50))
    product_type = payload.get("product_type", "INTRADAY")
    order_type = payload.get("order_type", "MARKET")
    sl_order_type = payload.get("sl_order_type", "SL-M")
    qty_override = payload.get("qty_override")

    qty = int(qty_override) if qty_override else compute_qty(capital, risk_pct, entry, sl, multiplier)
    if qty <= 0:
        return {"ok": False, "error": "Computed qty <= 0. Check inputs."}

    entry_order = {
        "symbol": symbol,
        "side": side,
        "quantity": qty * multiplier,
        "order_type": order_type,
        "price": entry if order_type == "LIMIT" else None,
        "product_type": product_type,
        "validity": "DAY",
        "exchange": "NSE",
        "variety": "REGULAR",
        "tag": "risk-sizer",
    }
    eo = dhan.place_order(entry_order)
    if not eo.get("ok"):
        return {"ok": False, "error": f"Entry failed: {eo.get('error')}"}

    sl_order = {
        "symbol": symbol,
        "side": opposite_side(side),
        "quantity": qty * multiplier,
        "order_type": sl_order_type,
        "trigger_price": sl,
        "price": sl if sl_order_type == "SL-L" else None,
        "product_type": product_type,
        "validity": "DAY",
        "exchange": "NSE",
        "variety": "REGULAR",
        "tag": "risk-sizer-sl",
    }
    so = dhan.place_order(sl_order)
    if not so.get("ok"):
        return {"ok": False, "warn": f"Entry placed but SL failed: {so.get('error')}"}

    return {"ok": True, "entry": eo.get("data"), "sl": so.get("data")}
