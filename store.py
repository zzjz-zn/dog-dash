#!/usr/bin/env python3
"""状态读写：待办、狗狗心情、鸡汤。全部落在 data/*.json，纯标准库。"""

import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

PET_LINES = [
    "汪！摸一下要收加班费的。",
    "这条需求，我说了不算。",
    "再摸我就趴你工位上了。",
    "别慌，先喝口水。",
    "今天也是认真打工的一天。",
    "我刚把尾巴摇成了风扇。",
    "你手好凉，先去捂一下。",
    "周报写了吗？…算了别问了。",
    "我听见键盘声就知道你回来了。",
    "摸摸头，今天也算过关。",
    "汪！这活儿我陪你干完。",
    "困了就眯五分钟，我放哨。",
]


def _load(name, default):
    p = DATA / name
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default


def _save(name, obj):
    (DATA / name).write_text(
        json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def todos():
    return _load("todos.json", {"next_id": 1, "items": []})


def counts():
    items = todos()["items"]
    return {
        "todo": [i for i in items if i.get("status") == "todo"],
        "done": [i for i in items if i.get("status") == "done"],
        "ignored": [i for i in items if i.get("status") == "ignored"],
    }


def set_status(todo_id, status):
    """status: todo | done | ignored"""
    d = todos()
    for it in d["items"]:
        if int(it["id"]) == int(todo_id):
            it["status"] = status
            it["done_at"] = date.today().isoformat() if status == "done" else None
            break
    _save("todos.json", d)


def add(text, note=""):
    d = todos()
    nid = int(d.get("next_id", 1))
    d["items"].append(
        {
            "id": nid,
            "text": text.strip(),
            "note": note.strip(),
            "status": "todo",
            "created": date.today().isoformat(),
            "done_at": None,
        }
    )
    d["next_id"] = nid + 1
    _save("todos.json", d)
    return nid


def state():
    return _load("state.json", {"line": "", "last_pet": None, "pet_count": 0})


# 作息：上午 08:30-11:30，下午 14:00-17:30（分钟数）
SCHEDULE = [(8 * 60 + 30, 11 * 60 + 30), (14 * 60, 17 * 60 + 30)]


def _fmt_gap(m):
    if m <= 0:
        return "0 分"
    h, mm = m // 60, m % 60
    if h and mm:
        return "%d 小时 %d 分" % (h, mm)
    if h:
        return "%d 小时" % h
    return "%d 分" % mm


def status_text(now=None):
    """按作息返回一句状态：周末 / 距上班 / 距下班 / 午休 / 已下班。"""
    now = now or datetime.now()
    if now.weekday() >= 5:
        return "周末 · 不用上班"
    m = now.hour * 60 + now.minute
    (s1, e1), (s2, e2) = SCHEDULE
    if m < s1:
        return "距上班 " + _fmt_gap(s1 - m)
    if m < e1:
        return "上午 · 距下班 " + _fmt_gap(e1 - m)
    if m < s2:
        return "午休 · 距上班 " + _fmt_gap(s2 - m)
    if m < e2:
        return "下午 · 距下班 " + _fmt_gap(e2 - m)
    if m == e2:
        return "刚下班"
    return "已下班 " + _fmt_gap(m - e2)


def dogs():
    return _load("dogs.json", {"dogs": []}).get("dogs", [])


def current_dog(now=None):
    """每小时轮换：index = 当前小时 % 狗的数量。凑满 12 只就是 12 小时一轮。"""
    ds = dogs()
    if not ds:
        return None, 0
    now = now or datetime.now()
    idx = now.hour % len(ds)
    return ds[idx], idx


def current_line():
    st = state()
    lp = st.get("last_pet")
    if lp:
        try:
            if (
                datetime.now() - datetime.fromisoformat(lp) < timedelta(seconds=90)
                and st.get("line")
            ):
                return st["line"]
        except ValueError:
            pass
    dog, _ = current_dog()
    if dog and dog.get("lines"):
        return dog["lines"][0]
    return "汪。"


def pet():
    dog, idx = current_dog()
    lines = dog.get("lines") if dog else PET_LINES
    line = random.choice(lines or PET_LINES)
    st = state()
    st["line"] = line
    st["last_pet"] = datetime.now().isoformat(timespec="seconds")
    st["pet_count"] = int(st.get("pet_count", 0)) + 1
    _save("state.json", st)
    return {
        "line": line,
        "dog": dog.get("label", "") if dog else "",
        "index": idx + 1,
        "total": len(dogs()),
    }


def quote_of_day():
    qs = _load("quotes.json", {"quotes": ["慢一点没关系，别停就好。"]})["quotes"]
    return qs[date.today().toordinal() % len(qs)]
