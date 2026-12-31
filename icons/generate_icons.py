#!/usr/bin/env python3
"""komalog PWA アイコン生成スクリプト。

ネイビー背景に座席表（3x3グリッド、中央だけオレンジ）のモチーフを描く。
使い方: python3 generate_icons.py   （このフォルダにPNGを出力）
"""
import os
from PIL import Image, ImageDraw

NAVY = (21, 34, 56, 255)        # #152238
NAVY_SOFT = (36, 54, 86, 255)   # #243656
ORANGE = (230, 126, 34, 255)    # #e67e22
WHITE = (255, 255, 255, 255)
SEAT = (238, 242, 246, 255)     # #eef2f6

OUT = os.path.dirname(os.path.abspath(__file__))


def draw_icon(size, full_bleed=False, safe_ratio=1.0):
    """size: 出力px。full_bleed: 角丸なし全面背景（maskable/apple用）。
    safe_ratio: モチーフを中央に寄せる割合（maskableのセーフゾーン対策）。"""
    scale = 4  # アンチエイリアス用に大きく描いて縮小
    s = size * scale
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if full_bleed:
        d.rectangle([0, 0, s, s], fill=NAVY)
    else:
        r = int(s * 0.22)
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=NAVY)

    # 座席グリッド 3x3
    area = s * 0.62 * safe_ratio          # グリッド全体の大きさ
    gap = area * 0.09
    cell = (area - gap * 2) / 3
    x0 = (s - area) / 2
    y0 = (s - area) / 2 - s * 0.03 * safe_ratio
    cell_r = int(cell * 0.24)
    for row in range(3):
        for col in range(3):
            x = x0 + col * (cell + gap)
            y = y0 + row * (cell + gap)
            fill = ORANGE if (row == 1 and col == 1) else SEAT
            d.rounded_rectangle([x, y, x + cell, y + cell], radius=cell_r, fill=fill)

    # 教卓（グリッド下の横バー）
    bar_w = area * 0.55
    bar_h = max(4, int(s * 0.035 * safe_ratio))
    bx = (s - bar_w) / 2
    by = y0 + area + s * 0.07 * safe_ratio
    d.rounded_rectangle([bx, by, bx + bar_w, by + bar_h],
                        radius=bar_h // 2, fill=WHITE)

    return img.resize((size, size), Image.LANCZOS)


def main():
    jobs = [
        ('icon-192.png', draw_icon(192)),
        ('icon-512.png', draw_icon(512)),
        # maskable: 全面背景＋モチーフをセーフゾーン（中央80%）内に収める
        ('icon-maskable-512.png', draw_icon(512, full_bleed=True, safe_ratio=0.78)),
        # apple-touch-icon: iOS側で角丸マスクされるので全面背景・透過なし
        ('apple-touch-icon.png', draw_icon(180, full_bleed=True).convert('RGB')),
    ]
    for name, img in jobs:
        path = os.path.join(OUT, name)
        img.save(path)
        print(name, img.size)


if __name__ == '__main__':
    main()
