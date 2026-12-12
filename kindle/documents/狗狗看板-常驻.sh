#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 常驻占屏（会停掉系统 UI）
#
# 为什么必须停 UI：fbink 只是往屏幕贴图，Kindle 的 framework 一重绘（回书库、
# 时钟刷新）就会把图盖掉。停掉 framework 后屏幕才真的归我们。
#
# 退出方式：长按电源键约 20 秒强制重启（UI 会随系统一起回来）。
# 进入常驻后 USB 可能不再挂载，要拷文件请先重启。

SERVER="https://zzjz-zn.github.io/dog-dash"
DIR="/mnt/us/documents/.dogdash"
IMG="$DIR/dash.png"
PID="$DIR/dash.pid"
FBINK="/mnt/us/libkh/bin/fbink"
INTERVAL=600
SELF="/mnt/us/documents/狗狗看板-常驻.sh"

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

fetch() {
    if command -v curl >/dev/null 2>&1; then
        curl -s --max-time 20 "$SERVER/dash.png" -o "$IMG.part" 2>/dev/null
    else
        wget -q -T 20 -O "$IMG.part" "$SERVER/dash.png" 2>/dev/null
    fi
    if [ -s "$IMG.part" ]; then
        mv "$IMG.part" "$IMG"
    fi
    rm -f "$IMG.part"
    [ -s "$IMG" ]
}

paint() {
    [ -s "$IMG" ] || return 1
    if [ -x "$FBINK" ]; then
        "$FBINK" -q -f -g "file=$IMG"
    elif command -v eips >/dev/null 2>&1; then
        eips -f -g "$IMG"
    else
        return 1
    fi
}

# 子进程：干活
if [ "$DOG_LOOP" = "1" ]; then
    mkdir -p "$DIR"
    echo $$ > "$PID"
    lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1

    # 先确认能出图，再停 UI：否则会留下一块什么都没有的屏幕
    fetch
    if [ ! -s "$IMG" ]; then
        lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
        rm -f "$PID"
        exit 1
    fi
    paint

    stop_ui
    sleep 3
    paint

    while [ -f "$PID" ]; do
        sleep "$INTERVAL"
        # 拉不到就什么都不做：不刷、不闪，屏幕保留上一张
        if fetch; then paint; fi
    done

    start_ui
    lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
    exit 0
fi

mkdir -p "$DIR"
DOG_LOOP=1 nohup sh "$SELF" >/dev/null 2>&1 &
sleep 1
echo "已启动。屏幕会先刷一次，然后系统 UI 关闭。"
