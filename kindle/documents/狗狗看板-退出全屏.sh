#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 退出全屏（恢复屏保，退回书库）

DIR="/mnt/us/documents/.dogdash"
PID="$DIR/full.pid"

if [ -f "$PID" ]; then
    kill "$(cat "$PID")" 2>/dev/null
    rm -f "$PID"
fi
lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
echo "已退出全屏模式"
