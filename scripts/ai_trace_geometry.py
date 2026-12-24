# -*- coding: utf-8 -*-
"""用 Illustrator「技术绘图」预设对无文字底图做 1:1 描摹，导出 AI + SVG。

用法:
  python ai_trace_geometry.py <input.png> <output.ai> [--svg output.svg] [--preset 17] [--keep-ref]

依赖: Pillow, pywin32, 本机已安装 Illustrator (Windows)。
AI 文档结构: 第一层“锁定原图参考”隐藏并锁定; 第二层“纯几何线稿_技术绘图”为展开后的描摹路径。
"""
import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

import win32com.client
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_image")
    ap.add_argument("output_ai")
    ap.add_argument("--svg", default=None, help="SVG 输出路径，默认与 AI 同名 .svg")
    ap.add_argument("--preset", type=int, default=17, help="tracingPresetsList 索引，默认 17=技术绘图")
    ap.add_argument("--keep-ref", action="store_true", help="SVG 导出时保留隐藏的参考图层")
    args = ap.parse_args()

    img = Path(args.input_image).resolve()
    ai_path = Path(args.output_ai).resolve()
    svg_path = Path(args.svg).resolve() if args.svg else ai_path.with_suffix(".svg")
    ai_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    for p in (ai_path, svg_path):
        if p.exists():
            p.unlink()

    W, H = Image.open(img).size
    log_path = Path(tempfile.gettempdir()) / f"ai_trace_{int(time.time())}.log"
    log_path.write_text("", encoding="utf-8")

    def fwd(p):
        return json.dumps(str(p).replace("\\", "/"))

    js = f"""
var LOG = {fwd(log_path)};
function log(s) {{ var f=new File(LOG); f.open('a'); f.encoding='UTF8'; f.writeln(String(s)); f.close(); }}
try {{
  app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
  var doc = app.documents.add(DocumentColorSpace.RGB, {W}, {H});
  while (doc.layers.length > 1) doc.layers[doc.layers.length-1].remove();
  var refLayer = doc.layers[0]; refLayer.name = '锁定原图参考';
  var refFile = File({fwd(img)});
  var ref = refLayer.placedItems.add();
  ref.file = refFile;
  ref.position=[0,{H}]; ref.width={W}; ref.height={H};
  try {{ ref.embed(); }} catch(e) {{}}
  ref.locked = true;

  var traceLayer = doc.layers.add(); traceLayer.name = '纯几何线稿_技术绘图';
  var raster = traceLayer.placedItems.add();
  raster.file = refFile;
  raster.position=[0,{H}]; raster.width={W}; raster.height={H};
  var t = raster.trace();
  var presetName = app.tracingPresetsList[{args.preset}];
  log('preset=' + presetName);
  t.tracing.tracingOptions.loadFromPreset(presetName);
  app.redraw();
  t.tracing.expandTracing();
  log('expanded');

  var aiOpts = new IllustratorSaveOptions();
  doc.saveAs(File({fwd(ai_path)}), aiOpts);
  log('ai saved');
  if (!{str(args.keep_ref).lower()}) refLayer.visible = false;
  var svgOpts = new ExportOptionsSVG();
  svgOpts.embedRasterImages = false;
  doc.exportFile(File({fwd(svg_path)}), ExportType.SVG, svgOpts);
  log('svg saved');
  doc.close(SaveOptions.DONOTSAVECHANGES);
  'OK';
}} catch(e) {{
  log('ERROR ' + e + ' line=' + (e.line || '?'));
  try {{ app.activeDocument.close(SaveOptions.DONOTSAVECHANGES); }} catch(e2) {{}}
  throw e;
}}
"""
    app = win32com.client.Dispatch("Illustrator.Application")
    time.sleep(1)
    print(app.DoJavaScript(js))
    print(log_path.read_text(encoding="utf-8", errors="replace"))
    print(ai_path, ai_path.stat().st_size if ai_path.exists() else 0)
    print(svg_path, svg_path.stat().st_size if svg_path.exists() else 0)


if __name__ == "__main__":
    main()