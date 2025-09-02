import os
import json
import requests
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

DHAN_CLIENT_ID = os.getenv("DHAN_CLIENT_ID", "")
DHAN_ACCESS_TOKEN = os.getenv("DHAN_ACCESS_TOKEN", "")


class DhanClient:
    # Minimal stub client for Dhan.
    # - Reads DHAN_CLIENT_ID and DHAN_ACCESS_TOKEN from environment/.env
    # - Sends a POST to an example endpoint path (verify with Dhan docs)
    # - Returns structured dict {"ok": bool, "data": ..., "error": ...}

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or "https://api.dhan.co"  # ⚠️ verify base URL
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "clientId": DHAN_CLIENT_ID or "",
            "accessToken": DHAN_ACCESS_TOKEN or "",
        })

        if not DHAN_CLIENT_ID or not DHAN_ACCESS_TOKEN:
            print("⚠️  DHAN credentials missing. Fill .env (DHAN_CLIENT_ID, DHAN_ACCESS_TOKEN).")

    def place_order(self, order: Dict[str, Any]) -> Dict[str, Any]:
        # Replace this stub with Dhan's official order endpoint & payload spec.
        # Example path used below is '/orders' — confirm with DhanHQ docs.
        try:
            url = f"{self.base_url}/orders"  # ⚠️ confirm exact path
            resp = self.session.post(url, data=json.dumps(order), timeout=10)
            if 200 <= resp.status_code < 300:
                try:
                    return {"ok": True, "data": resp.json()}
                except Exception:
                    return {"ok": True, "data": {"raw_text": resp.text}}
            else:
                return {"ok": False, "error": f"HTTP {resp.status_code}: {resp.text}"}
        except Exception as e:
            return {"ok": False, "error": str(e)}
