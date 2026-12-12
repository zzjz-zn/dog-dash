#!/usr/bin/env python3
"""天气：Open-Meteo（免费、免 key），缓存 20 分钟。纯标准库。"""

import json
import time
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
PLACE = DATA / "place.json"
CACHE = DATA / "weather_cache.json"
TTL = 1200
UA = "Mozilla/5.0 (KindleDash)"

# WMO 天气代码 → 中文
WMO = {
    0: "晴", 1: "晴间多云", 2: "多云", 3: "阴",
    45: "雾", 48: "雾凇",
    51: "毛毛雨", 53: "毛毛雨", 55: "毛毛雨",
    56: "冻雨", 57: "冻雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    66: "冻雨", 67: "冻雨",
    71: "小雪", 73: "中雪", 75: "大雪", 77: "雪粒",
    80: "阵雨", 81: "阵雨", 82: "强阵雨",
    85: "阵雪", 86: "阵雪",
    95: "雷阵雨", 96: "雷阵雨", 99: "雷阵雨",
}


def place():
    import geo

    return geo.place()


def _read_cache():
    if not CACHE.exists():
        return None
    try:
        return json.loads(CACHE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _fetch(p):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=%.4f&longitude=%.4f"
        "&current=temperature_2m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min,weather_code"
        "&timezone=auto&forecast_days=2"
    ) % (p["lat"], p["lon"])
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=8) as r:
        d = json.loads(r.read().decode("utf-8"))

    cur = d.get("current", {})
    daily = d.get("daily", {})
    code = int(cur.get("weather_code", 0))
    data = {
        "cur": round(float(cur.get("temperature_2m", 0))),
        "cond": WMO.get(code, "多云"),
        "tmax": round(float(daily["temperature_2m_max"][0])),
        "tmin": round(float(daily["temperature_2m_min"][0])),
        "tomorrow_cond": WMO.get(int(daily["weather_code"][1]), ""),
        "tomorrow_max": round(float(daily["temperature_2m_max"][1])),
        "tomorrow_min": round(float(daily["temperature_2m_min"][1])),
    }
    CACHE.write_text(json.dumps({"ts": time.time(), "lat": p["lat"], "lon": p["lon"], "data": data}, ensure_ascii=False),
                     encoding="utf-8")
    return data


def get_weather():
    p = place()
    cache = _read_cache()
    same_place = (
        cache
        and abs(cache.get("lat", -999) - p["lat"]) < 0.05
        and abs(cache.get("lon", -999) - p["lon"]) < 0.05
    )
    if cache and same_place and time.time() - cache.get("ts", 0) < TTL:
        return cache.get("data")
    try:
        return _fetch(p)
    except Exception:
        return cache.get("data") if cache else None


def weather_text():
    w = get_weather()
    if not w:
        return ""
    return "%s · %s %d° · 今日 %d–%d°" % (
        place().get("city", ""),
        w["cond"],
        w["cur"],
        w["tmin"],
        w["tmax"],
    )


def clothing_text():
    """根据当前温度和天气给一句穿衣/带伞建议。"""
    w = get_weather()
    if not w:
        return ""
    t = w["cur"]
    cond = w["cond"]

    if t <= 5:
        wear = "羽绉服"
    elif t <= 10:
        wear = "昵外套 + 毛衣"
    elif t <= 15:
        wear = "外套 + 长袖"
    elif t <= 20:
        wear = "薄外套"
    elif t <= 25:
        wear = "长袖或衬衫"
    else:
        wear = "短袖"

    tips = []
    if "雨" in cond or "雪" in cond:
        tips.append("带伞")
    if t >= 28:
        tips.append("防晒")
    if w.get("tmax", 0) - w.get("tmin", 0) >= 8:
        tips.append("早晚温差大")

    return "穿 " + wear + (" · " + " · ".join(tips) if tips else "")


def weather_tomorrow():
    w = get_weather()
    if not w or not w.get("tomorrow_cond"):
        return ""
    return "明日 %s %d–%d°" % (w["tomorrow_cond"], w["tomorrow_min"], w["tomorrow_max"])


if __name__ == "__main__":
    print(weather_text())
    print(weather_tomorrow())
