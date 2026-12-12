#!/bin/sh
# DontUseFBInk
# 狗狗打工屋 · 打开交互版（实验）
# 会尝试唤起内置浏览器并关屏保；包名在 5.16.2.1.1 上未经验证，
# 没反应就手动在书签里打开页面（两种模式可以共存，不冲突）。

URL="https://zzjz-zn.github.io/dog-dash/"

lipc-set-prop com.lab126.powerd preventScreenSaver 1 >/dev/null 2>&1

started=0
for pkg in com.lab126.browser com.lab126.chromebar com.lab126.mesquite; do
    if lipc-set-prop com.lab126.appmgrd start "app://$pkg" >/dev/null 2>&1; then
        started=1
        break
    fi
done

if [ "$started" = "0" ] && [ -x /mnt/us/libkh/bin/fbink ]; then
    /mnt/us/libkh/bin/fbink -q "浏览器没起来，请手动打开书签"
    sleep 3
    sh "/mnt/us/documents/狗狗看板-贴图刷新.sh" >/dev/null 2>&1
fi
