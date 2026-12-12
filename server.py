#!/usr/bin/env python3
"""狗狗打工屋 · 局域网看板服务（纯标准库）

    python3 server.py                 # 0.0.0.0:8790
    python3 server.py --port 9000

路由:
    /                    看板（?tab=todo|done|ignored）
    /todo/<id>/<action>  切换状态：done / ignore / todo
    /api/pet             摸狗，返回 {line, mood}
    /api/state           当前状态 JSON
    /healthz             存活检查
"""

import argparse
import json
import mimetypes
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import render
import store

CONFIG = {"refresh": 600, "port": 8790}
ASSETS = Path(__file__).resolve().parent / "assets"


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.168.1.1", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Handler(BaseHTTPRequestHandler):
    server_version = "DogDash/0.1"

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        raw = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def _redirect(self, target):
        self.send_response(303)
        self.send_header("Location", target)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        path = u.path
        q = parse_qs(u.query)
        tab = (q.get("tab") or ["todo"])[0]
        if tab not in render.TAB_LABEL:
            tab = "todo"
        try:
            page = int((q.get("page") or ["0"])[0])
        except ValueError:
            page = 0

        try:
            if path in ("/", "/index.html"):
                self._send(200, render.render(tab, CONFIG["refresh"], page))

            elif path.startswith("/todo/"):
                parts = [p for p in path.split("/") if p]
                # /todo/<id>/<action>
                if len(parts) == 3 and parts[2] in ("done", "ignore", "todo"):
                    store.set_status(parts[1], parts[2])
                self._redirect("/?tab=%s&page=%d" % (tab, page))

            elif path == "/pet":
                # 无 JS 时的兜底：摸一下再跳回来
                store.pet()
                self._redirect("/?tab=%s&page=%d" % (tab, page))

            elif path == "/api/pet":
                self._send(
                    200,
                    json.dumps(store.pet(), ensure_ascii=False),
                    "application/json; charset=utf-8",
                )

            elif path == "/api/state":
                cnt = store.counts()
                self._send(
                    200,
                    json.dumps(
                        {
                            "line": store.current_line(),
                            "counts": {k: len(v) for k, v in cnt.items()},
                        },
                        ensure_ascii=False,
                    ),
                    "application/json; charset=utf-8",
                )

            elif path == "/dash.png":
                import shot

                out = Path(__file__).resolve().parent / "data" / "dash.png"
                shot.render_png("http://127.0.0.1:%d/" % CONFIG["port"], out)
                self._send(200, out.read_bytes(), "image/png")

            elif path.startswith("/assets/"):
                rel = path[len("/assets/") :]
                target = (ASSETS / rel).resolve()
                # 只允许 assets 目录下的真实文件，挡住 ../ 穿越
                if ASSETS.resolve() in target.parents and target.is_file():
                    ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
                    self._send(200, target.read_bytes(), ctype)
                else:
                    self._send(404, "not found", "text/plain; charset=utf-8")

            elif path == "/healthz":                self._send(200, "ok", "text/plain; charset=utf-8")

            elif path == "/favicon.ico":                self._send(204, b"", "image/x-icon")

            else:
                self._send(404, "not found", "text/plain; charset=utf-8")

        except Exception as exc:
            import traceback

            traceback.print_exc()
            self._send(500, "<pre>error:\n%s</pre>" % exc)

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--refresh", type=int, default=600, help="整页刷新秒数")
    args = ap.parse_args()
    CONFIG["refresh"] = args.refresh
    CONFIG["port"] = args.port

    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print("Kindle 打开: http://%s:%d/" % (lan_ip(), args.port))
    print("Ctrl+C 停止")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
