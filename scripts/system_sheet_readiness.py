"""Live read-only probe, no prices published."""
import json
import os
from pathlib import Path
from common.system_sheet_marketplace import inspect
from common.rakuten import fetch_items
from common.yahoo_shopping import YahooShopping

def main():
    try:
        category = next(c for c in json.loads((Path(__file__).resolve().parents[1] / "config/categories.json").read_text(encoding="utf-8")) if c["id"] == "system-toilet-sheets")
        client = YahooShopping(os.getenv("YAHOO_APP_ID",""),os.getenv("YAHOO_AFFILIATE_ID",""))
        report = inspect(client,category,fetch_items)
    except Exception:
        print("System sheet diagnostic unavailable.")
        return 1
    print("SYSTEM_SHEET_PROBE "+json.dumps(report,ensure_ascii=False,sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
