#!/usr/bin/env python3
"""把看板渲染成 Kindle 原生分辨率灰度 PNG（贴图常驻模式用）。"""

import subprocess
import tempfile
from pathlib import Path

from PIL import Image

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HERE = Path(__file__).resolve().parent


def render_png(url, out_path, css_w=536, css_h=724, scale=2):
    tmp = Path(tempfile.mkdtemp()) / "shot.png"
    subprocess.run(
        [
            CHROME,
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=%d" % scale,
            "--window-size=%d,%d" % (css_w, css_h),
            "--screenshot=%s" % tmp,
            url,
        ],
        capture_output=True,
        timeout=60,
    )
    if not tmp.exists():
        raise RuntimeError("Chrome 截图失败")
    im = Image.open(tmp).convert("L")
    target = (css_w * scale, css_h * scale)
    if im.size != target:
        canvas = Image.new("L", target, 255)
        canvas.paste(im.crop((0, 0, min(im.width, target[0]), min(im.height, target[1]))), (0, 0))
        im = canvas
    im.save(out_path, "PNG", optimize=True)
    return Path(out_path), im.size


if __name__ == "__main__":
    p, size = render_png("http://127.0.0.1:8790/", str(HERE / "data" / "dash.png"))
    print(p, size)
