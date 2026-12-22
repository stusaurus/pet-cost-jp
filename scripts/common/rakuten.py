import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260701"
MIN_REQUEST_INTERVAL = 1.35
MAX_RETRIES = 4
_last_request_at = 0.0


def first_image(item):
    value = item.get("mediumImageUrls") or item.get("smallImageUrls") or []
    if not isinstance(value, list) or not value:
        return ""
    first = value[0]
    if isinstance(first, dict):
        first = first.get("imageUrl") or first.get("url") or ""
    return str(first or "").replace("http://", "https://")


def _throttle():
    global _last_request_at
    now = time.monotonic()
    wait = MIN_REQUEST_INTERVAL - (now - _last_request_at)
    if wait > 0:
        time.sleep(wait)
    _last_request_at = time.monotonic()


def _open_json(req):
    for attempt in range(MAX_RETRIES):
        _throttle()
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return json.loads(res.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == MAX_RETRIES - 1:
                raise
            retry_after = error.headers.get("Retry-After") if error.headers else None
            try:
                delay = max(float(retry_after), 2.5)
            except (TypeError, ValueError):
                delay = 2.5 * (attempt + 1)
            time.sleep(delay)
    raise RuntimeError("Rakuten API retry loop exhausted")


def fetch_items(keyword: str, pages: int = 2, hits: int = 30, shop_code: str = '', *, free_only: bool = False):
    app_id = os.environ.get("RAKUTEN_APPLICATION_ID")
    access_key = os.environ.get("RAKUTEN_ACCESS_KEY")
    affiliate_id = os.environ.get("RAKUTEN_AFFILIATE_ID", "")
    if not app_id or not access_key:
        raise RuntimeError("RAKUTEN_APPLICATION_ID and RAKUTEN_ACCESS_KEY are required")

    out = []
    for page in range(1, pages + 1):
        params = {
            "applicationId": app_id,
            "keyword": keyword,
            "hits": hits,
            "page": page,
            "format": "json",
            "formatVersion": 2,
            "availability": 1,
            "field": 0,
        }
        if free_only:
            params["postageFlag"] = 1  # Search filter: postage included only.
        if affiliate_id:
            params["affiliateId"] = affiliate_id
        if shop_code:
            params["shopCode"] = shop_code
        url = API_URL + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(
            url,
            headers={
                "accessKey": access_key,
                # The Rakuten app is registered with the former address; keep sending it
                # until the app registration itself is updated.
                "Origin": "https://stusaurus.github.io",
                "Referer": "https://stusaurus.github.io/pet-cost-jp/",
                "User-Agent": "pet-cost-jp/0.2",
            },
        )
        payload = _open_json(req)
        rows = payload.get("items") or payload.get("Items") or []
        for row in rows:
            item = row.get("Item", row) if isinstance(row, dict) else {}
            if not isinstance(item, dict):
                continue
            out.append({
                "name": str(item.get("itemName") or ""),
                "price": int(float(item.get("itemPrice") or 0)),
                "url": str(item.get("affiliateUrl") or item.get("itemUrl") or ""),
                "shop": str(item.get("shopName") or ""),
                "image": first_image(item),
                "review_average": float(item.get("reviewAverage") or 0),
                "review_count": int(float(item.get("reviewCount") or 0)),
                "postage_flag": item.get("postageFlag"),
            })
    return out
