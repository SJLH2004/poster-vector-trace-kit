---
name: poster-vector-trace-kit
description: 把位图海报/信息图里的几何版式元素 1:1 重建为干净可编辑的矢量线稿（AI + SVG），供 Illustrator 编辑和 After Effects 做动画。适用场景：用户要求“对着原图/模板 1:1 建几何图形”“把海报转矢量”“去文字后描线稿”“PS 重建几何图形总是不稳”，或需要把扁平插画风海报的圆环、扇区、卡片、六边形、信息柱、时间轴、虚线等独立成矢量。核心路线：先在位图底图上擦净文字与污点（被误擦的规则元件用代码重绘补回），再用 Illustrator COM 的「技术绘图」图像描摹预设逐张描摹并导出 AI/SVG，最后渲染预览逐张目检。
---

# 海报几何 1:1 矢量重建（Illustrator 技术绘图描摹）

把“位图海报 → 矢量线稿”做稳的流程。手工在 PS 里用脚本重建形状（ActionManager）或 OpenCV 猜轮廓都不可靠；用 Illustrator 自带的图像描摹预设对**无文字底图**描摹，是实测最接近 1:1 的路线。

## 适用边界

- 适合：扁平色块/描边的信息图、信息可视化海报、模板版式里的几何元素（圆盘扇区、环形刻度、六边形、圆角卡片、虚线轴、信息柱、分隔线、图标外框等）。
- 不强行矢量化：复杂版画插画、人物、器物、纸纹。描摹会把它们的内部排线也带进来，交付时说明“插画区属位图参考，进 AI 后按群组删除或替换为嵌入位图”。
- 文字不描成轮廓：先擦字，交给用户另起原生文字层（同时可交付 OCR 文字坐标清单）。
- 预设“技术绘图”描出的是 `fill:none; stroke:#000` 的描边线稿（近似钢笔画），适合转矢量/AE 描边动画；不要期待描出闭合实色填充块。

## 工作流

### 1. 准备无文字底图

1. 保留一份未擦字的原图作为对齐参考（该分册若裁黑边后补边对齐，记录 native 尺寸）。
2. 用 OCR（rapidocr_onnxruntime 等）定位文字框，再对文本框区域补擦：按框外一圈像素的中位色平填，或 inpaint。
3. **逐张裁剪放大目检**：OCR 会漏字（如匾额首字、工序小字），也会把规则元件整块擦没（如该分册一组信息柱被擦空）。
4. 补擦残留字：`scripts/erase_boxes.py`。
5. 被误擦的规则元件：直接按原坐标用 PIL 代码重绘（圆角矩形外框 + 柱面 + 上下帽线），比 inpaint 更干净可控；示例见 `references/workflow.md`。
6. 坐标轴刻度数字等也算文字，用户说“文字不需要”时一并擦掉。

### 2. Illustrator 技术绘图描摹

```powershell
# 需要本机有 Illustrator 2023、pywin32、Pillow；Python 用带 win32com 的那个解释器
& $py scripts\ai_trace_geometry.py 底图.png 输出.ai --svg 输出.svg
```

- 脚本用 `win32com.client.Dispatch("Illustrator.Application")` + `DoJavaScript(jsx)`。
- 过程：新建 RGB 文档 → 锁定原图参考层（嵌入并隐藏）→ 新层放同一底图 → `placedItem.trace()` → `tracingOptions.loadFromPreset(app.tracingPresetsList[17])`（17 = “技术绘图”）→ `app.redraw()` → `expandTracing()` → 存 AI → 隐藏参考层 → `exportFile` 存 SVG。
- 逐张跑、逐张出 AI 和 SVG；单张约需几十秒到一两分钟。详见 `references/illustrator-trace-notes.md`。

### 3. 渲染预览并目检

```powershell
& $py scripts\render_svg_preview.py 输出.svg 预览.png 900
```

用 Edge headless 把 SVG 渲染成 PNG，读图工具逐张看全图和关键局部放大：
- 该有的几何元素是否都在（对照原海报逐项点名：扇区、圆环刻度、六边形、信息柱、时间轴、卡片、虚线……）
- 有没有残留文字轮廓、糊块、缺失元件
- 交付前必须真正看过渲染结果，不能只做 XML 校验

### 4. 整理交付

按季节/分册建交付包目录，分 `01_AI源文件 / 02_SVG矢量 / 03_验收预览 / 04_参考底图 / README`，旧版本与实验文件移进 `归档_旧版本与实验`。不要把含文字轮廓的旧版当主交付。

## 排错要点

- 碎线多、图形缺失：检查底图是否干净、分辨率是否够、是否误用了“线稿图”或自调 tracingOptions（实测自调二值/灰度/描边参数会断线、黑块、碎点，不如直接用预设）。
- 深色/浅色相邻区域：不要用 inpaint，改用中位色平填只擦字；被整块擦掉的元件用代码重绘。
- 换机器/环境：Illustrator 是 Windows 桌面软件，必须在装有 Illustrator 的环境执行；其他环境只做底图清理与预览渲染。

## 脚本与参考

- `scripts/ai_trace_geometry.py <底图.png> <输出.ai> [--svg 输出.svg] [--preset 17] [--keep-ref]`
- `scripts/erase_boxes.py <输入.png> <输出.png> x0,y0,x1,y1 ...`（按外圈中位色平填擦除）
- `scripts/render_svg_preview.py <svg> <out.png> [width]`
- `references/workflow.md`：底图清理细节与重绘信息柱示例
- `references/illustrator-trace-notes.md`：Illustrator COM 预设列表与踩坑记录