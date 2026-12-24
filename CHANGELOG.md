# Changelog

## v1.0.0 — 2026-12-24

- 首次公开发布。
- 路线：位图海报 → 擦字底图（OCR 定位 + 中位色平填 + 误擦元件代码重绘）→ Illustrator「技术绘图」预设描摹并展开 → 导出 AI / SVG → Edge headless 渲染预览逐张目检。
- 3 个脚本：`ai_trace_geometry.py`（Illustrator COM 描摹）、`erase_boxes.py`（矩形框中位色平填擦除）、`render_svg_preview.py`（SVG 预览渲染）。
- 2 篇参考：`workflow.md`（底图清理与重绘示例）、`illustrator-trace-notes.md`（COM 与预设踩坑）。
- `selftest.py` + GitHub Actions CI。