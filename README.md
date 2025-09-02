# Dhan Risk-Based Auto-Quantity Tool

A simple Streamlit app that **auto-calculates order quantity** from a fixed risk % and stop-loss distance, and **places orders via Dhan** (entry + immediate SL order).

> ⚠️ Use in **paper / mock** first. Market trading is risky. Lot sizes & product availability can change. Verify all values with your broker.

---

## Features
- Position sizing: `qty = floor( (capital * risk%) / (abs(entry - SL) * contract_multiplier) )`
- Supports NSE Futures & Options (editable instrument list; override lot size/multiplier in UI)
- Place **entry** order and then **instant stop-loss** order (SL-M or SL-L) via a pluggable Dhan client
- Dry-run mode, order preview, and CSV logs in `logs/orders.csv`
- Sensible checks: min 1 lot, tick-size alignment, price guardrails
- Optional TradingView webhook JSON → computes qty from risk inputs and calls the same order function (small FastAPI server)

---

## Quick Start

1. **Create a Dhan API access token** (per your DhanHQ docs).
2. Download and open this folder in VS Code/PyCharm.
3. Create & edit your `.env` (or set environment vars directly):
```
DHAN_CLIENT_ID=your-dhan-client-id
DHAN_ACCESS_TOKEN=your-dhan-access-token
```
4. Install deps:
```
python -m venv .venv
# activate venv (Windows) .venv\Scripts\activate    (Linux/Mac) source .venv/bin/activate
pip install -r requirements.txt
```
5. Run the Streamlit app:
```
streamlit run streamlit_app.py
```
6. (Optional) Run webhook server for TradingView alerts:
```
uvicorn webhook:app --host 0.0.0.0 --port 7860 --reload
```

> In TradingView alert box, set **Webhook URL** to `http://<your-ip>:7860/tv`, and use a JSON payload like:
```json
{
  "symbol": "NIFTY24SEPFUT",
  "side": "BUY",
  "entry": 24125.0,
  "sl": 24075.0,
  "capital": 500000,
  "risk_pct": 0.01,
  "multiplier": 50,
  "product_type": "INTRADAY",
  "order_type": "LIMIT",
  "sl_order_type": "SL-M",
  "qty_override": null
}
```

---

## Dhan API Integration

This project ships with a **stub** Dhan client (`dhan_client.py`). Fill the `place_order` function with the actual REST call or use the official/community SDK as you prefer. The app passes a normalized order dict:
```python
{
  "symbol": "...",
  "side": "BUY"/"SELL",
  "quantity": 50,
  "order_type": "MARKET"/"LIMIT",
  "price": 123.45,
  "product_type": "CNC"/"INTRADAY"/"MARGIN",
  "validity": "DAY"/"IOC",
  "exchange": "NSE",
  "variety": "REGULAR",
  "tag": "risk-sizer"
}
```

Then for SL:
```python
{
  "symbol": "...",
  "side": "SELL"/"BUY",         # opposite of entry side
  "quantity": 50,
  "order_type": "SL-M"/"SL-L",  # stop-market or stop-limit
  "trigger_price": 120.0,
  "price": 120.0,               # for SL-L
  ...
}
```

**Important:** Symbols, varieties, and product types may differ at Dhan. Confirm exact params in their docs before going live.

---

## Files
- `streamlit_app.py` – main UI/logic
- `risk_sizer.py` – position sizing, validation helpers
- `dhan_client.py` – stub Dhan API client (replace with real call)
- `webhook.py` – FastAPI webhook for TradingView alerts
- `requirements.txt` – deps
- `.env.example` – environment variables template
- `logs/orders.csv` – created automatically on first order

---

## Disclaimer
For educational purposes. No warranty. You are responsible for compliance with broker/exchange rules.
