import json
import os
from pathlib import Path
from common.litter_marketplace import inspect, inspect_shipping, inspect_multipacks, CANDIDATE_PRODUCTS
from common.rakuten import fetch_items
from common.yahoo_shopping import YahooShopping

ROOT = Path(__file__).resolve().parents[1]


def main():
    try:
        category = next(c for c in json.loads((ROOT / "config/categories.json").read_text(encoding="utf-8")) if c["id"] == "cat-litter")
        client = YahooShopping(os.getenv("YAHOO_APP_ID", ""), os.getenv("YAHOO_AFFILIATE_ID", ""))
        report = inspect(client, category, fetch_items)
    except Exception:
        print("Cat litter marketplace diagnostic unavailable.")
        return 1
    print("LITTER_VERIFIED_OFFERS " + json.dumps(report, ensure_ascii=False, sort_keys=True))
    try:
        shipping_report = inspect_shipping(client, category, fetch_items)
    except Exception:
        print("Cat litter free-shipping diagnostic unavailable.")
        return 1
    print("LITTER_SHIPPING_PROBE " + json.dumps(shipping_report, ensure_ascii=False, sort_keys=True))
    print("Shipping flags and caveat screening only; address-specific checkout totals and multi-bag shipping are not verified.")
    try:
        pack_report = inspect_multipacks(client, category, fetch_items)
    except Exception:
        print("Cat litter multipack diagnostic unavailable.")
        return 1
    print("LITTER_MULTIPACK_PROBE " + json.dumps(pack_report, ensure_ascii=False, sort_keys=True))
    try:
        new_report = inspect(client, category, fetch_items, products=CANDIDATE_PRODUCTS)
    except Exception:
        print("Cat litter new JAN diagnostic unavailable.")
        return 1
    print("LITTER_NEW_JAN_PROBE " + json.dumps(new_report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
