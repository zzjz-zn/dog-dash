#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 全屏模式（不停系统 UI，靠高频重绘占屏）
#
# 思路：不 stop framework，保留触屏和书库；每 60 秒拉一张新图整帧重绘，
# 用频率赢过系统重绘。代价是每分钟闪一下。
# 退出：点「狗狗看板-退出全屏」，不需要重启。

SERVER="https://zzjz-zn.github.io"
DIR="/mnt/us/documents/.dogdash"
IMG="$DIR/dash.png"
PID="$DIR/full.pid"
FBINK="/mnt/us/libkh/bin/fbink"
INTERVAL=120
SELF="/mnt/us/documents/狗狗看板-全屏模式.sh"
LOG="$DIR/full.log"

log() { echo "[$(date +%H:%M:%S)] $*" >> "$LOG" 2>/dev/null; }
FDIR="/usr/java/lib/fonts"
CLOCK_FONT="$FDIR/Bookerly-Bold.ttf"
[ -f "$CLOCK_FONT" ] || CLOCK_FONT="$FDIR/Amazon-Ember-Bold.ttf"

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

# PNG 里时钟/状态是留白的，这里按新版式的坐标盖上去
stamp() {
    [ -x "$FBINK" ] || return 0
    "$FBINK" -q -t "regular=$CLOCK_FONT,px=150,top=86,left=560" "$(date +%H:%M)" 2>/dev/null
    cjk=""
    for f in CJK.ttf STHeiti.ttf Hei.ttf DroidSansFallback.ttf simsun.ttc; do
        [ -f "$FDIR/$f" ] && { cjk="$FDIR/$f"; break; }
    done
    [ -n "$cjk" ] && "$FBINK" -q -t "regular=$cjk,px=22,top=258,left=580" "$(status_text)" 2>/dev/null
    return 0
}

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

if [ "$FULL_LOOP" = "1" ]; then
    mkdir -p "$DIR"
    log "worker start pid=$$"
    echo $$ > "$PID"
    lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1

    if fetch; then log "fetch ok"; else log "fetch FAIL"; fi
    if paint; then log "paint ok"; else log "paint FAIL"; fi
    stamp
    log "first paint done"

    while [ -f "$PID" ]; do
        sleep "$INTERVAL"
        if fetch; then
            log "refetch ok"
            paint
            stamp
        else
            log "refetch FAIL"
        fi
    done

    lipc-set-prop com.lab126.powerd preventScreenSaver 0 >/dev/null 2>&1
    exit 0
fi

mkdir -p "$DIR"
log "=== launcher start ==="
kill_all
log "kill_all done"
sleep 1
FULL_LOOP=1 nohup sh "$SELF" >>"$LOG" 2>&1 &
log "spawned worker"
sleep 2
log "launcher exit"
echo "全屏模式已启动：每 $((INTERVAL/60)) 分钟重绘一次"
