#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 屏幕常亮
#
# 只关掉屏保/自动休眠，不碰系统 UI，所以：
#   - 不需要重启就能退出（点「取消常亮」）
#   - 浏览器照常能点、能切 tab、能勾待办
# 用法：先用浏览器打开看板，再点这个。

DIR="/mnt/us/documents/.dogdash"
LOG="$DIR/awake.log"
mkdir -p "$DIR"

lipc-set-prop com.lab126.powerd preventScreenSaver 1
rc=$?

{
    echo "=== $(date) ==="
    echo "set rc=$rc"
    echo "readback=$(lipc-get-prop com.lab126.powerd preventScreenSaver 2>&1)"
} >> "$LOG" 2>&1

tail -3 "$LOG"
