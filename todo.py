#!/usr/bin/env python3
"""待办命令行入口（给我用，也给你用）。

    python3 todo.py list
    python3 todo.py add "明天交周报"
    python3 todo.py done 3
    python3 todo.py ignore 3
    python3 todo.py restore 3
"""

import sys

import store


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]

    if cmd == "list":
        cnt = store.counts()
        for key, label in (("todo", "待办"), ("done", "已完成"), ("ignored", "忽略")):
            print("== %s (%d)" % (label, len(cnt[key])))
            for it in cnt[key]:
                print("  %2s  %s" % (it["id"], it["text"]))
        return

    if cmd == "add":
        text = " ".join(sys.argv[2:]).strip()
        if not text:
            print("用法: python3 todo.py add \"内容\"")
            return
        print("已加入 #%d: %s" % (store.add(text), text))
        return

    if cmd in ("done", "ignore", "restore"):
        if len(sys.argv) < 3:
            print("用法: python3 todo.py %s <id>" % cmd)
            return
        status = {"done": "done", "ignore": "ignored", "restore": "todo"}[cmd]
        store.set_status(sys.argv[2], status)
        print("已把 #%s 标记为 %s" % (sys.argv[2], status))
        return

    print("未知命令:", cmd)


if __name__ == "__main__":
    main()
