#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 停止（恢复系统 UI + 屏保）

DIR="/mnt/us/documents/.dogdash"
PID="$DIR/dash.pid"

if [ -f "$PID" ]; then
    kill "$(cat "$PID")" 2>/dev/null
    rm -f "$PID"
fi

# 把系统 UI 拉回来（常驻会把 framework 停掉）
if command -v start >/dev/null 2>&1; then start framework >/dev/null 2>&1; fi
if command -v initctl >/dev/null 2>&1; then initctl start framework >/dev/null 2>&1; fi
if [ -x /etc/init.d/framework ]; then /etc/init.d/framework start >/dev/null 2>&1; fi
start lab126_gui >/dev/null 2>&1

lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
