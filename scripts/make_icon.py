#!/usr/bin/env python3
"""make_icon.py — ebook-typesetting 技能图标（市场头像，不进 WorkBuddy 包）。

照 Tealun Dev PDCA 的 make_avatar.py 口径：PIL 程序化绘制，1536 大图绘制后
缩小到 512×512 PNG，上传 WorkBuddy 时在技能页面单独选图标文件。

图形：深青绿底 + 米白打开的书本几何形（两页 + 书脊线 + 页内行线）+ 一枚金色书签带。
运行：python3 scripts/make_icon.py，产物 assets/icon-512.png。
"""
from pathlib import Path

from PIL import Image, ImageDraw

S = 1536  # draw size, downscaled to 512
OUT = Path(__file__).resolve().parent.parent / "assets" / "icon-512.png"

TEAL = (12, 54, 46)        # 深青绿
CREAM = (243, 234, 211)    # 米白书页
LINE = (96, 128, 118)      # 页内行线（青灰）
GOLD = (201, 162, 39)      # 书签金


def main() -> None:
    img = Image.new("RGB", (S, S), TEAL)
    d = ImageDraw.Draw(img)
    cx = S // 2

    # 打开的书：两页多边形，中缝处下凹
    book = [
        (400, 500), (cx, 592), (1136, 500),
        (1136, 1036), (cx, 944), (400, 1036),
    ]
    d.polygon(book, fill=CREAM)
    # 书脊线
    d.line([cx, 592, cx, 944], fill=LINE, width=18)
    # 页内行线（左右各三行，示意文字行）
    for i, y in enumerate((640, 736, 832)):
        d.line([486, y - i * 6, 690, y - 26 - i * 6], fill=LINE, width=22)
        d.line([846, y - 26 - i * 6, 1050, y - i * 6], fill=LINE, width=22)
    # 书本底边厚度（深一号的米色，几何投影）
    d.polygon([(400, 1036), (cx, 944), (1136, 1036), (1136, 1096), (cx, 1004), (400, 1096)], fill=(214, 202, 168))

    # 金色书签带：自书页下缘垂下，燕尾缺口
    bx0, bx1, by0 = 884, 972, 980
    d.polygon([(bx0, by0), (bx1, by0), (bx1, 1230), ((bx0 + bx1) // 2, 1164), (bx0, 1230)], fill=GOLD)

    img = img.resize((512, 512), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, 512x512)")


if __name__ == "__main__":
    main()
