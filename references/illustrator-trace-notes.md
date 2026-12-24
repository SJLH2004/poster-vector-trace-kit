# Illustrator COM 与图像描摹踩坑记录（Windows, Illustrator 2023）

## 连接方式

```python
import win32com.client
app = win32com.client.Dispatch("Illustrator.Application")
app.DoJavaScript(jsx)   # 返回 jsx 最后一个表达式；JSX 里用 File 写日志到临时文件再读回
```

- `app.Visible` 只读，不能赋值。
- `IllustratorSaveOptions.compatibility` 赋值曾报 Invalid enumeration，用默认 `new IllustratorSaveOptions()` 即可。
- 脚本耗时几十秒到一两分钟，务必在后台跑并用日志文件确认进度。

## 描摹预设

`app.tracingPresetsList` 是字符串数组，预设名随语言版本变化，索引稳定（简体中文版实测）：

| 索引 | 名称 | 备注 |
|---|---|---|
| 17 | 技术绘图 | 本次主用：描边线稿、连续、碎点少、文字也会被描成轮廓 |
| 16 | 线稿图 | 更密更细，不如技术绘图干净 |
| 14 | 素描图稿 | — |
| 3 | 黑白 | 实色填充块，易糊 |
| 4 | 轮廓 | — |

JSX 关键调用：

```javascript
var t = raster.trace();
t.tracing.tracingOptions.loadFromPreset(app.tracingPresetsList[17]);
app.redraw();
t.tracing.expandTracing();
```

- `raster` 是图层里的 `placedItem`；先设 `position=[0,H]; width=W; height=H` 保证 1:1 像素对齐。
- 不要自己调 `tracingOptions` 的阈值/灰度/描边参数：实测会断线、黑块、碎点，不如直接用预设。
- 底图必须是“无文字、几何完整、像素对齐”的 PNG；描摹质量九成取决于底图。

## 文档结构与导出

- 层级：`doc.layers[0]` 重命名为 `锁定原图参考`（嵌入并 `locked=true`）；新建层 `纯几何线稿_技术绘图`。
- 导出 SVG 前把参考层 `visible=false`；`ExportOptionsSVG().embedRasterImages=false`。
- AI 存的是描摹路径（`<path style="fill:none;stroke:#000000;stroke-width:2">`），不是可编辑文本层；SVG 文件通常几百 KB，AI 因含嵌入位图参考约 7–9 MB。
- AI 导出的 SVG 头为 `encoding="iso-8859-1"`，读文件时注意编码。

## 渲染预览

- 用 Edge headless（`msedge.exe --headless=new --screenshot=... file:///...`）最省事，本机默认有 Edge。
- 预览一律把 SVG 临时改宽高再截，避免不同工具渲染尺寸不一致；截完删除临时 SVG。