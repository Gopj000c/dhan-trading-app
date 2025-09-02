"""
Dual-mode Dhan Trading App with Correct Instrument Download
----------------------------------------------------------
Now fetches instrument master from Dhan’s published CSV.gz file:
    https://images.dhan.co/api-data/api-scrip-master.csv.gz

Filters instruments to only **NSE_FNO** and **BSE_FNO** segments by default.
Falls back to CLI mode if Streamlit is unavailable.
"""

from __future__ import annotations
import os
import io
import math
import gzip
import argparse
import pandas as pd
from datetime import datetime

# --- Optional imports with graceful fallbacks ---
try:
    import streamlit as st  # type: ignore
    HAS_STREAMLIT = True
except Exception:
    st = None
    HAS_STREAMLIT = False

try:
    import requests  # type: ignore
    HAS_REQUESTS = True
except Exception:
    requests = None
    HAS_REQUESTS = False

try:
    from dotenv import load_dotenv  # type: ignore
    HAS_DOTENV = True
except Exception:
    def load_dotenv(*_args, **_kwargs):
        return None
    HAS_DOTENV = False

# Try to import project utilities; provide safe fallbacks if missing
try:
    from risk_sizer import compute_qty as _compute_qty, validate_prices as _validate_prices, DEFAULT_MULTIPLIERS as _DEFAULT_MULTIPLIERS, opposite_side as _opposite_side  # type: ignore
    HAVE_RISK_SIZER = True
except Exception:
    HAVE_RISK_SIZER = False

    def _compute_qty(capital: float, risk_pct: float, entry: float, sl: float, multiplier: int) -> int:
        if multiplier <= 0:
            return 0
        per_unit_risk = abs(entry - sl) * float(multiplier)
        if per_unit_risk <= 0:
            return 0
        risk_amt = max(0.0, capital) * max(0.0, risk_pct)
        lots = math.floor(risk_amt / per_unit_risk)
        return int(max(0, lots))

    def _validate_prices(entry: float, sl: float) -> tuple[bool, str]:
        if entry <= 0 or sl <= 0:
            return False, "Entry/SL must be > 0"
        if abs(entry - sl) < 1e-9:
            return False, "Entry and SL cannot be equal"
        return True, "ok"

    _DEFAULT_MULTIPLIERS = {"NIFTY_FUT": 50, "BANKNIFTY_FUT": 25}

    def _opposite_side(side: str) -> str:
        s = (side or "").upper()
        return "SELL" if s == "BUY" else "BUY"

compute_qty = _compute_qty
validate_prices = _validate_prices
DEFAULT_MULTIPLIERS = _DEFAULT_MULTIPLIERS
opposite_side = _opposite_side

# If you wired the real API, import it (optional)
try:
    from dhan_client import DhanClient  # type: ignore
    HAS_DHAN = True
except Exception:
    DhanClient = None
    HAS_DHAN = False

INSTRUMENT_FILE = "dhan_instruments.csv"

# --- Utilities ---
def fetch_instruments(save_path: str, use_streamlit_ui: bool = False) -> bool:
    """Fetch Dhan instrument master from CSV.gz, decompress, and save."""
    if not HAS_REQUESTS:
        msg = "`requests` not available"
        if use_streamlit_ui and HAS_STREAMLIT:
            st.sidebar.error(msg)
        else:
            print("[ERR]", msg)
        return False

    url = "https://images.dhan.co/api-data/api-scrip-master.csv.gz"
    try:
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            try:
                content = gzip.decompress(resp.content)
            except Exception:
                content = resp.content
            with open(save_path, "wb") as f:
                f.write(content)
            if use_streamlit_ui and HAS_STREAMLIT:
                st.sidebar.success("✅ Instrument list updated from Dhan")
            else:
                print("[OK] Instruments downloaded →", save_path)
            return True
        else:
            msg = f"HTTP {resp.status_code}"
            if use_streamlit_ui and HAS_STREAMLIT:
                st.sidebar.error("❌ Failed to fetch instruments (" + msg + ")")
            else:
                print("[ERR] Failed to fetch instruments:", msg)
            return False
    except Exception as e:
        if use_streamlit_ui and HAS_STREAMLIT:
            st.sidebar.error(f"❌ Error fetching instruments: {e}")
        else:
            print("[ERR] Exception while fetching instruments:", e)
        return False


def ensure_instruments_updated(save_path: str, use_streamlit_ui: bool = False) -> None:
    if not os.path.exists(save_path):
        fetch_instruments(save_path, use_streamlit_ui)
        return
    file_time = datetime.fromtimestamp(os.path.getmtime(save_path))
    if file_time.date() != datetime.now().date():
        fetch_instruments(save_path, use_streamlit_ui)


def load_instruments(path: str | None) -> pd.DataFrame | None:
    if not path or not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    rename_map = {
        "TradingSymbol": "tradingSymbol",
        "SecurityId": "securityId",
        "ExchangeSegment": "exchangeSegment",
        "LotSize": "lotSize",
        "TickSize": "tickSize",
    }
    for k, v in rename_map.items():
        if k in df.columns and v not in df.columns:
            df.rename(columns={k: v}, inplace=True)
    if "securityId" in df.columns:
        df["securityId"] = df["securityId"].astype(str)
    for col in ("lotSize", "tickSize"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    # 🔎 Default filter: only NSE_FNO and BSE_FNO
    if "exchangeSegment" in df.columns:
        df = df[df["exchangeSegment"].isin(["NSE_FNO", "BSE_FNO"])]
    return df


def filter_instruments(df: pd.DataFrame, query: str, exchange_hint: str | None) -> pd.DataFrame:
    out = df
    if query:
        s = str(query).strip().upper()
        if "tradingSymbol" in out.columns:
            out = out[out["tradingSymbol"].str.upper().str.contains(s, na=False)]
    if exchange_hint and exchange_hint != "(any)" and "exchangeSegment" in out.columns:
        out = out[out["exchangeSegment"] == exchange_hint]
    return out

# (rest of the file remains the same as in the previous version, including run_streamlit_app, run_cli, and run_tests)
