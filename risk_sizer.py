
import math

TICK_SIZES = {
    "NSE_EQ": 0.05,
    "NSE_FO": 0.05,
}

# Default multipliers (lot size) – verify with exchange/broker. Override in UI if needed.
DEFAULT_MULTIPLIERS = {
    "NIFTY_FUT": 50,
    "BANKNIFTY_FUT": 15,
    "FINNIFTY_FUT": 40,
}

def round_to_tick(price: float, tick: float) -> float:
    return round(round(price / tick) * tick, 2)

def compute_qty(capital: float, risk_pct: float, entry: float, sl: float, multiplier: int) -> int:
    if capital <= 0 or risk_pct <= 0 or multiplier <= 0:
        return 0
    risk_rupees = capital * risk_pct
    sl_distance = abs(entry - sl)
    if sl_distance <= 0:
        return 0
    per_lot_risk = sl_distance * multiplier
    qty_lots = int(risk_rupees // per_lot_risk)
    return max(qty_lots, 0)

def validate_prices(entry: float, sl: float) -> tuple[bool, str]:
    if entry <= 0 or sl <= 0:
        return False, "Entry/SL must be > 0."
    if entry == sl:
        return False, "Entry and SL cannot be equal."
    return True, ""

def opposite_side(side: str) -> str:
    return "SELL" if side.upper() == "BUY" else "BUY"
