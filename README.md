# poster-vector-trace-kit

[![CI](https://github.com/SJLH2004/poster-vector-trace-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/SJLH2004/poster-vector-trace-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

把位图海报 / 信息图里的**几何版式元素 1:1 重建为干净可编辑的矢量线稿**（AI + SVG），供 Illustrator 继续编辑、或交给 After Effects 做描边 / 镜头动画。

*Rebuild the geometric layout elements of a flat bitmap poster / infographic as clean, editable vector line art (AI + SVG) at 1:1, ready for Illustrator editing or After Effects stroke animation.*

---

## 为什么是这条路

手工在 PS 里用脚本重建形状（ActionManager）不稳；用 OpenCV 猜轮廓对描边/虚线/刻度基本无解。实测最稳的路线是：

1. **在位图阶段把文字与污点擦干净**（被误擦的规则元件用代码按原坐标重绘补回）；
2. 用 **Illustrator COM 的「技术绘图」图像描摹预设**逐张描摹并展开，导出 `.ai` + `.svg`；
3. 用 **Edge headless 渲染 SVG 预览**，逐张目检后再交付。

## 适用边界

| 适合 | 不适合 / 不要硬做 |
|---|---|
| 扁平色块 / 描边的信息图、信息可视化海报、模板版式里的几何元素（圆盘扇区、环形刻度、六边形、圆角卡片、虚线轴、信息柱、分隔线、图标外框等） | 复杂版画插画、人物、器物、纸纹——描摹会把内部排线一起带进来；交付时说明「插画区属位图参考，进 AI 后按群组删除或替换为嵌入位图」 |
| 要转成矢量线稿、做描边动画 | 文字不描成轮廓：先擦字，交给用户另起原生文字层（可同时交付 OCR 文字坐标清单） |
| — | 「技术绘图」描出的是 `fill:none; stroke:#000` 的描边线稿（近似钢笔画），不要期待闭合实色填充块 |

## 工作流（四步）

### 1. 准备无文字底图

1. 保留一份**未擦字的原图**作为对齐参考（若裁过黑边后补边对齐，记录 native 尺寸）。
2. 用 OCR（`rapidocr_onnxruntime` 等）定位文字框，再对文本框区域补擦：按框外一圈像素的中位色平填，或 inpaint。
3. **逐张裁剪放大目检**：OCR 会漏字（如匾额首字、工序小字），也会把规则元件整块擦没（如一组信息柱被擦空）。
4. 补擦残留字：`scripts/erase_boxes.py`。
5. 被误擦的规则元件：直接按原坐标用 PIL 代码重绘（圆角矩形外框 + 柱面 + 上下帽线），比 inpaint 更干净可控；示例见 `references/workflow.md`。
6. 坐标轴刻度数字等也算文字，用户说「文字不需要」时一并擦掉。

### 2. Illustrator「技术绘图」描摹

```powershell
# 需要本机有 Illustrator 2023、pywin32、Pillow
python scripts\ai_trace_geometry.py 底图.png 输出.ai --svg 输出.svg
```

- 脚本用 `win32com.client.Dispatch("Illustrator.Application")` + `DoJavaScript(jsx)`。
- 过程：新建 RGB 文档 → 锁定原图参考层（嵌入并隐藏）→ 新层放同一底图 → `placedItem.trace()` → `tracingOptions.loadFromPreset(app.tracingPresetsList[17])`（17 =「技术绘图」，简体中文版实测）→ `app.redraw()` → `expandTracing()` → 存 AI → 隐藏参考层 → `exportFile` 存 SVG。
- 逐张跑、逐张出 AI 和 SVG；单张约需几十秒到一两分钟。详见 `references/illustrator-trace-notes.md`。

### 3. 渲染预览并目检

```powershell
python scripts\render_svg_preview.py 输出.svg 预览.png 900
```

用 Edge headless 把 SVG 渲染成 PNG，逐张看全图和关键局部放大：

- 该有的几何元素是否都在（对照原海报逐项点名：扇区、圆环刻度、六边形、信息柱、时间轴、卡片、虚线……）
- 有没有残留文字轮廓、糊块、缺失元件
- **交付前必须真正看过渲染结果，不能只做 XML 校验**

### 4. 整理交付

按分册建交付包目录：`01_AI源文件 / 02_SVG矢量 / 03_验收预览 / 04_参考底图 / README`，旧版本与实验文件移进 `归档_旧版本与实验`。不要把含文字轮廓的旧版当主交付。

## 排错要点

| 现象 | 原因与处理 |
|---|---|
| 碎线多、图形缺失 | 检查底图是否干净、分辨率是否够、是否误用了「线稿图」或自调 tracingOptions（实测自调二值/灰度/描边参数会断线、黑块、碎点，不如直接用预设） |
| 擦完出现糊斑 / 错色灰块 | 深色 / 浅色相邻区域不要用 inpaint，改用中位色平填只擦字；被整块擦掉的元件用代码重绘 |
| 换机器 / 环境 | Illustrator 是 Windows 桌面软件，必须在装有 Illustrator 的环境执行；其他环境只做底图清理与预览渲染 |

## 资源索引

| 文件 | 用途 |
|---|---|
| `references/workflow.md` | 底图清理细节与重绘信息柱示例 |
| `references/illustrator-trace-notes.md` | Illustrator COM 预设列表与踩坑记录 |
| `scripts/ai_trace_geometry.py` | `<底图.png> <输出.ai> [--svg 输出.svg] [--preset 17] [--keep-ref]`：技术绘图描摹并导出 AI / SVG |
| `scripts/erase_boxes.py` | `<输入.png> <输出.png> x0,y0,x1,y1 ... [--pad 10]`：按外圈中位色平填擦除 |
| `scripts/render_svg_preview.py` | `<svg> <out.png> [width]`：Edge headless 渲染预览 |

```bash
python selftest.py
```

自测不需要 Illustrator：脚本编译、frontmatter、参考文档齐全、无个人路径扫描。

## 环境

- Windows + Illustrator 2023（简体中文版；其他语言版本预设索引可能不同，`--preset` 可调）+ `pywin32`
- Pillow / numpy；预览渲染需要 Microsoft Edge
- 仓库**不包含**任何字体、图片、模型或音频素材

## 许可

MIT — 见 [LICENSE](LICENSE)。