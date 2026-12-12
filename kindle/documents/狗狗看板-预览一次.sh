#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 预览一次（显示 2 分钟后自动回书库）
#
# 会短暂停掉系统 UI，所以能看到不被书库盖住的整屏；2 分钟后自动恢复 UI。
# 适合验证效果，不适合长期放。

SERVER="https://zzjz-zn.github.io/dog-dash"
DIR="/mnt/us/documents/.dogdash"
IMG="$DIR/dash.png"
FBINK="/mnt/us/libkh/bin/fbink"

stop_ui() {
    if command -v stop >/dev/null 2>&1; then stop framework >/dev/null 2>&1; fi
    if command -v initctl >/dev/null 2>&1; then initctl stop framework >/dev/null 2>&1; fi
    if [ -x /etc/init.d/framework ]; then /etc/init.d/framework stop >/dev/null 2>&1; fi
    stop lab126_gui >/dev/null 2>&1
}

start_ui() {
    if command -v start >/dev/null 2>&1; then start framework >/dev/null 2>&1; fi
    if command -v initctl >/dev/null 2>&1; then initctl start framework >/dev/null 2>&1; fi
    if [ -x /etc/init.d/framework ]; then /etc/init.d/framework start >/dev/null 2>&1; fi
    start lab126_gui >/dev/null 2>&1
}

mkdir -p "$DIR"

if command -v curl >/dev/null 2>&1; then
    curl -s --max-time 30 "$SERVER/dash.png" -o "$IMG.part" 2>/dev/null
else
    wget -q -T 30 -O "$IMG.part" "$SERVER/dash.png" 2>/dev/null
fi
[ -s "$IMG.part" ] && mv "$IMG.part" "$IMG"
rm -f "$IMG.part"
[ -s "$IMG" ] || exit 1

lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1
stop_ui
sleep 3

if [ -x "$FBINK" ]; then
    "$FBINK" -q -f -g "file=$IMG"
elif command -v eips >/dev/null 2>&1; then
    eips -f -g "$IMG"
fi

sleep 120
start_ui
lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
