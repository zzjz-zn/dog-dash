#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 退出全屏（恢复屏保，退回书库）

DIR="/mnt/us/documents/.dogdash"
PID="$DIR/full.pid"

kill_all() {
    if [ -f "$PID" ]; then
        kill "$(cat "$PID")" 2>/dev/null
        rm -f "$PID"
    fi
    # 文件改了但旧进程还在跑：按进程名全部找出来杀掉（排除自己）
    if command -v ps >/dev/null 2>&1; then
        for p in $(ps -ef 2>/dev/null | grep "狗狗看板-全屏模式" | grep -v grep | awk '{print $2}'); do
            [ "$p" = "$$" ] && continue
            kill "$p" 2>/dev/null
        done
    fi
}

kill_all
lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
echo "已退出全屏模式"
