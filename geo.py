#!/usr/bin/env python3
"""按 IP 定位城市，结果缓存 24 小时。纯标准库。

链路（实测最稳）：先只取「出口 IP」，再拿这个 IP 去 ip-api 换中文地名与经纬度。
不用 ifconfig.co 自动定位——它把同一个杭州 IP 判成了香港九龙。
写回 data/place.json；把 mode 改成 "manual" 就不再自动覆盖。
"""

import json
import os
import time
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
PLACE = DATA / "place.json"
TTL = 86400
UA = "Mozilla/5.0 (KindleDash)"

IP_ECHO = [
    "https://ipinfo.io/ip",
    "https://ifconfig.me/ip",
    "https://icanhazip.com",
]

# 定位必须绕开系统代理：本机开着 Clash（127.0.0.1:7892），走代理会把出口算成香港
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _text(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with _OPENER.open(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore").strip()


def _json(url, timeout=8):
    return json.loads(_text(url, timeout))


def public_ip():
    """取多次、取众数：出口 IP 偶尔会在代理/移动网络间瞬跳。"""
    seen = []
    for u in IP_ECHO:
        try:
            ip = _text(u)
            if ip and len(ip) <= 45 and " " not in ip:
                seen.append(ip)
        except Exception:
            continue
    if not seen:
        return None
    return max(set(seen), key=seen.count)


TZ_COUNTRY = {
    "Asia/Shanghai": "CN", "Asia/Chongqing": "CN", "Asia/Urumqi": "CN",
    "Asia/Harbin": "CN", "Asia/Hong_Kong": "HK", "Asia/Taipei": "TW",
    "Asia/Macau": "MO", "Asia/Tokyo": "JP", "Asia/Seoul": "KR",
    "Asia/Singapore": "SG",
}


def tz_country():
    """系统时区对应的国家码，用来做一致性校验。"""
    try:
        zone = os.readlink("/etc/localtime").split("zoneinfo/")[-1]
    except OSError:
        zone = os.environ.get("TZ", "")
    return TZ_COUNTRY.get(zone, ""), zone


def _ipapi(ip=None):
    url = (
        "http://ip-api.com/json/%s"
        "?lang=zh-CN&fields=status,city,regionName,country,countryCode,lat,lon"
    ) % (ip or "")
    d = _json(url)
    if d.get("status") != "success":
        raise ValueError("ip-api: %s" % d.get("message", d.get("status")))
    return {
        "city": d["city"],
        "region": d.get("regionName", ""),
        "country": d.get("countryCode", ""),
        "lat": float(d["lat"]),
        "lon": float(d["lon"]),
        "source": "ip-api" + ("@" + ip if ip else ""),
    }


def _ifconfig():
    d = _json("https://ifconfig.co/json")
    return {
        "city": d.get("city") or "本地",
        "region": d.get("region_name", ""),
        "lat": float(d["latitude"]),
        "lon": float(d["longitude"]),
        "source": "ifconfig.co",
    }


def _locate_once():
    """取 3 次定位，优先选和国家（时区）一致的那个。"""
    want, zone = tz_country()
    tries = []
    for _ in range(3):
        ip = public_ip()
        try:
            got = _ipapi(ip)
        except Exception:
            got = None
        if got:
            tries.append(got)
            if not want or got.get("country") == want:
                return got
    if tries:
        best = tries[0]
        best["tz_mismatch"] = bool(want) and best.get("country") != want
        best["tz"] = zone
        return best
    try:
        return _ifconfig()
    finally:
        pass


def load_place():
    try:
        return json.loads(PLACE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"mode": "auto"}


def save_place(p):
    p["ts"] = int(time.time())
    PLACE.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")


def locate(force=False):
    p = load_place()
    fresh = p.get("ts") and time.time() - p["ts"] < TTL
    if p.get("mode") != "manual" and (force or not fresh or "lat" not in p):
        try:
            got = _locate_once()
            got["mode"] = "auto"
            save_place(got)
            return got
        except Exception:
            pass
    if "lat" in p:
        return p
    return {"city": "本地", "lat": 30.2943, "lon": 120.1663, "mode": "auto"}


def place():
    return locate()


if __name__ == "__main__":
    print(json.dumps(locate(force=True), ensure_ascii=False))
