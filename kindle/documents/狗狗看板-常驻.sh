#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 常驻占屏（停系统 UI）
#
# 图来自 GitHub Pages，每 10 分钟重拉；时钟每分钟用 fbink 自己盖上去，
# 所以哪怕电脑不开、页面半小时才更新，时间也是准的。
# 退出：长按电源约 20 秒重启。

SERVER="https://zzjz-zn.github.io/dog-dash"
DIR="/mnt/us/documents/.dogdash"
IMG="$DIR/dash.png"
PID="$DIR/dash.pid"
FBINK="/mnt/us/libkh/bin/fbink"
INTERVAL=600
SELF="/mnt/us/documents/狗狗看板-常驻.sh"
CJK="/usr/java/lib/fonts/CJK.ttf"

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

gap() {
    g=$1
    if [ "$g" -le 0 ]; then echo "0 分"; return; fi
    hh=$((g / 60)); mm=$((g % 60))
    if [ "$hh" -gt 0 ] && [ "$mm" -gt 0 ]; then echo "$hh 小时 $mm 分"
    elif [ "$hh" -gt 0 ]; then echo "$hh 小时"
    else echo "$mm 分"; fi
}

status_text() {
    hh=$(date +%H); mi=$(date +%M); wd=$(date +%u)
    m=$((10#$hh * 60 + 10#$mi))
    if [ "$wd" -ge 6 ]; then echo "周末 · 不用上班"; return; fi
    if [ "$m" -lt 510 ]; then echo "距上班 $(gap $((510 - m)))"
    elif [ "$m" -lt 690 ]; then echo "上午 · 距下班 $(gap $((690 - m)))"
    elif [ "$m" -lt 840 ]; then echo "午休 · 距上班 $(gap $((840 - m)))"
    elif [ "$m" -lt 1050 ]; then echo "下午 · 距下班 $(gap $((1050 - m)))"
    elif [ "$m" -eq 1050 ]; then echo "刚下班"
    else echo "已下班 $(gap $((m - 1050)))"; fi
}

fetch() {
    if command -v curl >/dev/null 2>&1; then
        curl -s --max-time 25 "$SERVER/dash.png?t=$(date +%s)" -o "$IMG.part" 2>/dev/null
    else
        wget -q -T 25 -O "$IMG.part" "$SERVER/dash.png" 2>/dev/null
    fi
    if [ -s "$IMG.part" ]; then mv "$IMG.part" "$IMG"; fi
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

# 把当前时间和状态盖到留白处（PNG 里这两块是空的）
stamp() {
    [ -x "$FBINK" ] || return 0
    "$FBINK" -q -t "$(date +%H:%M)" -x 32 -y 78 -S 110 2>/dev/null
    st=$(status_text)
    "$FBINK" -q -t "$st" -x 34 -y 188 -S 22 -F "$CJK" 2>/dev/null \
        || "$FBINK" -q -t "$st" -x 34 -y 188 -S 22 2>/dev/null
    return 0
}

if [ "$DOG_LOOP" = "1" ]; then
    mkdir -p "$DIR"
    echo $$ > "$PID"
    lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1

    fetch
    if [ ! -s "$IMG" ]; then
        lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
        rm -f "$PID"
        exit 1
    fi
    paint
    stamp

    stop_ui
    sleep 3
    paint
    stamp

    tick=0
    while [ -f "$PID" ]; do
        sleep 60
        tick=$((tick + 1))
        if [ $((tick % 10)) -eq 0 ]; then
            # 每 10 分钟重拉一张；拉不到就保留旧的，不刷
            if fetch; then paint; fi
        fi
        stamp
    done

    start_ui
    lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
    exit 0
fi

mkdir -p "$DIR"
DOG_LOOP=1 nohup sh "$SELF" >/dev/null 2>&1 &
sleep 1
echo "已启动：贴图 → 关 UI → 每分钟走字，每 10 分钟换图"
