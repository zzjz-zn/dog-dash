#!/usr/bin/env python3
"""构建静态站点到 site/：index.html + 资源 + dash.png。

给 GitHub Pages 用。和本地 server.py 共用同一套模板，
区别只是：资产用相对路径、交互改由浏览器直连 GitHub API。
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

import render
import store

HERE = Path(__file__).resolve().parent
SITE = HERE / "site"
CHROME = (
    shutil.which("google-chrome")
    or shutil.which("chromium")
    or shutil.which("chrome")
    or ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if Path("/Applications/Google Chrome.app").exists() else None)
)


def render_png(url, out_path, css_w=536, css_h=724, scale=2):
    if not CHROME:
        return None
    tmp = Path(tempfile.mkdtemp()) / "shot.png"
    subprocess.run(
        [
            CHROME, "--headless", "--no-sandbox", "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=%d" % scale,
            "--window-size=%d,%d" % (css_w, css_h), "--screenshot=%s" % tmp, url,
        ],
        capture_output=True, timeout=90,
    )
    if not tmp.exists():
        return None
    im = Image.open(tmp).convert("L")
    target = (css_w * scale, css_h * scale)
    if im.size != target:
        canvas = Image.new("L", target, 255)
        canvas.paste(im.crop((0, 0, min(im.width, target[0]), min(im.height, target[1]))), (0, 0))
        im = canvas
    im.save(out_path, "PNG", optimize=True)
    return out_path


def main():
    owner = sys.argv[1] if len(sys.argv) > 1 else ""
    repo = sys.argv[2] if len(sys.argv) > 2 else ""

    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)

    # 静态版：不翻页、不切 tab（贴图用第一页），交互靠前端
    html = render.render("todo", 600, 0, owner=owner, repo=repo, static=True)
    (SITE / "index.html").write_text(html, encoding="utf-8")
    # 备用入口：新文件名可以绕开设备上顽固的页面缓存
    (SITE / "board.html").write_text(html, encoding="utf-8")
    (SITE / "kiosk.html").write_text(html, encoding="utf-8")

    # 截图专用：去掉所有 <script>，让时钟/状态保持留白，交给设备自己盖
    import re
    html_ns = re.sub(r"(?is)<script.*?</script>", "", html)
    (SITE / "render.html").write_text(html_ns, encoding="utf-8")

    # 管理页（静态，前端直连 GitHub API）
    src_admin = HERE / "admin.html"
    if src_admin.exists():
        shutil.copy(src_admin, SITE / "admin.html")

    # 资源
    shutil.copytree(HERE / "assets", SITE / "assets")

    # 数据：公开可读，前端用来做交互后的即时回显
    shutil.copytree(HERE / "data", SITE / "data")

    # PNG：起一个临时 http 服务让 Chrome 打开，避免 file:// 下相对路径问题
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    import functools
    import threading

    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(SITE))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    png = render_png("http://127.0.0.1:%d/render.html" % port, SITE / "dash.png")
    srv.shutdown()
    (SITE / "render.html").unlink(missing_ok=True)

    print("index.html", (SITE / "index.html").stat().st_size, "bytes")
    print("dash.png", "ok" if png else "失败（找不到 chrome）")
    print("assets", len(list((SITE / "assets" / "dogs").glob("*.png"))), "张狗图")


if __name__ == "__main__":
    main()
