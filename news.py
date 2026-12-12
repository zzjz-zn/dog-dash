#!/usr/bin/env python3
"""AI 资讯：抓量子位 RSS，缓存 30 分钟。纯标准库。"""

import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
CACHE = DATA / "news_cache.json"
FEED = "https://www.qbitai.com/feed"
TTL = 1800
UA = "Mozilla/5.0 (KindleDash)"


def _read_cache():
    if not CACHE.exists():
        return None
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _fetch():
    req = urllib.request.Request(FEED, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=8) as r:
        raw = r.read()
    root = ET.fromstring(raw)
    items = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        if not title:
            continue
        stamp = ""
        pub = it.findtext("pubDate")
        if pub:
            try:
                stamp = parsedate_to_datetime(pub).strftime("%m-%d")
            except (TypeError, ValueError):
                stamp = ""
        items.append({"title": title, "date": stamp})
        if len(items) >= 10:
            break
    return items


def get_news(limit=3):
    cache = _read_cache()
    if cache and time.time() - cache.get("ts", 0) < TTL and cache.get("items"):
        return cache["items"][:limit]
    try:
        items = _fetch()
        if items:
            CACHE.write_text(
                json.dumps({"ts": time.time(), "items": items}, ensure_ascii=False),
                encoding="utf-8",
            )
            return items[:limit]
    except Exception:
        pass
    if cache and cache.get("items"):
        return cache["items"][:limit]
    return []


if __name__ == "__main__":
    for n in get_news(5):
        print(n["date"], n["title"])
