"""Read-only live probe for explicitly specified pet sheet multipacks."""
import json
import os
from pathlib import Path
from common.sheet_marketplace import inspect_multipacks
from common.rakuten import fetch_items
from common.yahoo_shopping import YahooShopping

def main():
    try:
        category = next(c for c in json.loads((Path(__file__).resolve().parents[1] / "config/categories.json").read_text(encoding="utf-8")) if c["id"] == "pet-sheets")
        client = YahooShopping(os.getenv("YAHOO_APP_ID",""), os.getenv("YAHOO_AFFILIATE_ID",""))
        report = inspect_multipacks(client, category, fetch_items)
    except Exception:
        print("Sheet multipack diagnostic unavailable.")
        return 1
    print("SHEET_MULTIPACK_PROBE " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
