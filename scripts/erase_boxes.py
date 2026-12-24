# -*- coding: utf-8 -*-
"""按矩形框擦除位图里的文字/污点：用框外一圈像素的中位色平填。

用法:
  python erase_boxes.py <input.png> <output.png> x0,y0,x1,y1 [x0,y0,x1,y1 ...] [--pad 10]

坐标是图片像素坐标 (左上原点)。适合纸色背景上的文字擦除；
深色底上的浅色文字或跨色块边缘处不要用，改为精确遮罩/重绘。
"""
import argparse

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_image")
    ap.add_argument("output_image")
    ap.add_argument("boxes", nargs="+", help="x0,y0,x1,y1")
    ap.add_argument("--pad", type=int, default=10, help="取色外圈宽度")
    args = ap.parse_args()

    im = Image.open(args.input_image).convert("RGB")
    arr = np.array(im)
    h, w = arr.shape[:2]
    for b in args.boxes:
        x0, y0, x1, y1 = [int(v) for v in b.split(",")]
        p = args.pad
        xa, ya = max(0, x0 - p), max(0, y0 - p)
        xb, yb = min(w - 1, x1 + p), min(h - 1, y1 + p)
        ring = np.concatenate([
            arr[ya:yb + 1, xa:x0].reshape(-1, 3),
            arr[ya:yb + 1, x1:xb + 1].reshape(-1, 3),
            arr[ya:y0, x0:x1 + 1].reshape(-1, 3),
            arr[y1:yb + 1, x0:x1 + 1].reshape(-1, 3),
        ])
        med = np.median(ring, axis=0).astype(np.uint8)
        arr[y0:y1 + 1, x0:x1 + 1] = med
        print("erased", (x0, y0, x1, y1), "fill", med.tolist())
    Image.fromarray(arr).save(args.output_image)
    print(args.output_image, (w, h))


if __name__ == "__main__":
    main()