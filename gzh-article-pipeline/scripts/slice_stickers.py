#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将 2 张横排 5 格的白底贴纸表自动切片、泛洪去白底（保留角色内部白色），
并导出为 180px 高清透明底 PNG 到 assets/stickers/。

用法：
  python3 scripts/slice_stickers.py --sheet1 sheet_1.png --sheet2 sheet_2.png
  python3 scripts/slice_stickers.py --sheet1 sheet_1.png --out-dir ./my_stickers
"""

import argparse
import os
from collections import deque

import numpy as np
from PIL import Image

SHEET1_ITEMS = ["01_chigua", "02_chazheng", "03_yihuo", "04_wuyu", "05_dingguogai"]
SHEET2_ITEMS = ["06_zhenxiang", "07_pofang", "08_baogan", "09_xingbiao", "10_shoucang"]


def remove_bg_floodfill(im_rgb: Image.Image, thr: int = 234, strip_contour: bool = False) -> Image.Image:
    arr = np.array(im_rgb).astype(np.int16)
    h, w, _ = arr.shape
    lum = (arr[:, :, 0] + arr[:, :, 1] + arr[:, :, 2]) / 3.0
    sat = np.max(arr, axis=2) - np.min(arr, axis=2)
    is_bg = (lum >= (198 if strip_contour else thr)) & (sat <= (18 if strip_contour else 22))

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_bg[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if is_bg[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if is_bg[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha = np.where(visited, 0, 255).astype(np.uint8)
    rgba = np.dstack([arr.astype(np.uint8), alpha])
    return Image.fromarray(rgba, mode="RGBA")


def slice_sheet(path: str, names: list, out_dir: str, count: int = 5, strip_contour: bool = False, height: int = 180):
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    col_w = sw / float(count)
    for i, slug in enumerate(names[:count]):
        x1 = int(max(0, i * col_w))
        x2 = int(min(sw, (i + 1) * col_w))
        crop = im.crop((x1, int(sh * 0.15), x2, int(sh * 0.85)))
        rgba = remove_bg_floodfill(crop, strip_contour=strip_contour)
        bbox = rgba.getbbox()
        if bbox:
            rgba = rgba.crop(bbox)
        tw = max(1, int(round(rgba.width * height / max(rgba.height, 1))))
        master = rgba.resize((tw, height), Image.Resampling.LANCZOS)
        padded = Image.new("RGBA", (master.width + 12, master.height + 12), (0, 0, 0, 0))
        padded.paste(master, (6, 6), master)
        dst = os.path.join(out_dir, f"{slug}.png")
        padded.save(dst, "PNG", optimize=True)
        print(f"OK {slug}.png -> {padded.size} ({os.path.getsize(dst) // 1024} KB)")


def main():
    default_out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "stickers")
    ap = argparse.ArgumentParser(description="切片导出透明底行内小贴纸 PNG")
    ap.add_argument("--sheet1", help="第 1 组贴纸表路径（吃瓜/查证/疑惑/无语/顶锅盖）")
    ap.add_argument("--sheet2", help="第 2 组贴纸表路径（真香/破防/爆肝/星标/先存着）")
    ap.add_argument("--out-dir", default=default_out, help=f"输出目录（默认 {default_out}）")
    ap.add_argument("--strip-contour", action="store_true", help="顺便去除贴纸外围极浅灰色描边环")
    ap.add_argument("--height", type=int, default=180, help="导出高清母版高度（默认 180px）")
    args = ap.parse_args()

    if not args.sheet1 and not args.sheet2:
        ap.error("请至少传入 --sheet1 或 --sheet2 之一")

    os.makedirs(args.out_dir, exist_ok=True)
    if args.sheet1:
        slice_sheet(args.sheet1, SHEET1_ITEMS, args.out_dir, strip_contour=args.strip_contour, height=args.height)
    if args.sheet2:
        slice_sheet(args.sheet2, SHEET2_ITEMS, args.out_dir, strip_contour=args.strip_contour, height=args.height)
    print(f"Done! 贴纸已保存至: {args.out_dir}")


if __name__ == "__main__":
    main()
