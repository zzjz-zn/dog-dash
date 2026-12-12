#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 取消常亮（恢复自动休眠）

DIR="/mnt/us/documents/.dogdash"
LOG="$DIR/awake.log"
mkdir -p "$DIR"

lipc-set-prop com.lab126.powerd preventScreenSaver 0
rc=$?

{
    echo "=== $(date) ==="
    echo "restore rc=$rc"
    echo "readback=$(lipc-get-prop com.lab126.powerd preventScreenSaver 2>&1)"
} >> "$LOG" 2>&1

tail -3 "$LOG"
