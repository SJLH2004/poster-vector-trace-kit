# -*- coding: utf-8 -*-
"""用 Edge headless 把 SVG 渲染成 PNG 预览。

用法:
  python render_svg_preview.py <in.svg> <out.png> [width=900]
"""
import re
import subprocess
import sys
import time
from pathlib import Path

svg = Path(sys.argv[1])
out_png = Path(sys.argv[2])
width = int(sys.argv[3]) if len(sys.argv) > 3 else 900
out_png.parent.mkdir(parents=True, exist_ok=True)
s = svg.read_text(encoding="utf-8")
m = re.search(r'width="([\d.]+)', s)
h = width * float(re.search(r'height="([\d.]+)', s).group(1)) / float(m.group(1))
s = re.sub(r'width="[^"]+"', f'width="{width}"', s, count=1)
s = re.sub(r'height="[^"]+"', f'height="{int(h)}"', s, count=1)
tmp = out_png.with_suffix(".tmp.svg")
tmp.write_text(s, encoding="utf-8")
edge_candidates = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
edge = next((p for p in edge_candidates if Path(p).exists()), None)
if not edge:
    raise SystemExit("Edge not found")
subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={width},{int(h)}", f"--screenshot={out_png}",
                tmp.as_uri()], check=False, capture_output=True, timeout=60)
time.sleep(0.5)
tmp.unlink(missing_ok=True)
print(out_png, out_png.exists(), out_png.stat().st_size if out_png.exists() else 0)