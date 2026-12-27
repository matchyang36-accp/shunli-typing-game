# -*- coding: utf-8 -*-
"""顺鲤成章 品牌主视觉生成：图标 / 首页封面 / favicon
风格与游戏内一致：米白底、橘金主色、白色键帽、跃鲤水花。
所有图形矢量式绘制，2x 超采样后缩小，锦鲤复用游戏内已定稿素材。
"""
from PIL import Image, ImageDraw, ImageFilter
import os, math

OUT = os.path.dirname(os.path.abspath(__file__))
KOI = Image.open(os.path.join(OUT, "koi.png")).convert("RGBA")
S = 2  # 超采样倍率

INK      = (47, 42, 38)
ORANGE   = (242, 140, 60)
DORANGE  = (223, 111, 36)
LORANGE  = (247, 165, 75)
GOLD     = (242, 207, 106)
CREAM    = (250, 247, 242)
PANEL    = (255, 253, 249)
WHITE    = (255, 255, 255)


def grad_v(w, h, top, bottom):
    """竖向线性渐变"""
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(4))
        d.line([(0, y), (w, y)], fill=c)
    return im


def grad_radial(w, h, center, inner, outer, r=None):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    cx, cy = center
    r = r or (w * 0.72)
    for y in range(h):
        for x in range(w):
            t = min(1.0, math.hypot(x - cx, y - cy) / r)
            px[x, y] = tuple(round(inner[i] + (outer[i] - inner[i]) * t) for i in range(4))
    return im


def keycap(d, box, fill=PANEL, edge=(227, 217, 203), glow=None, radius=14):
    """一枚白色键帽，可带橘色高亮边与呼吸亮圈"""
    x0, y0, x1, y1 = box
    if glow:
        d.rounded_rectangle((x0 - glow, y0 - glow, x1 + glow, y1 + glow),
                            radius=radius + glow, fill=(255, 214, 168, 90))
    d.rounded_rectangle((x0, y0 + 4, x1, y1 + 4), radius=radius, fill=(0, 0, 0, 26))
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=edge, width=max(2, int(S * 1.4)))
    d.rounded_rectangle((x0 + 5, y0 + 5, x1 - 5, y0 + 8), radius=3, fill=(255, 255, 255, 170))


def droplets(d, pts, color=(255, 255, 255, 220)):
    for x, y, r in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def wave(d, y, x0, x1, amp, color, width, phase=0):
    pts = []
    for x in range(int(x0), int(x1), max(2, S * 2)):
        pts.append((x, y + math.sin((x - x0) / 46 + phase) * amp))
    d.line(pts, fill=color, width=width, joint="curve")


def ripple(d, cx, cy, rx, color, width):
    d.arc((cx - rx, cy - rx * 0.30, cx + rx, cy + rx * 0.30), 0, 180, fill=color, width=width)


def paste_koi(canvas, cx, cy, w, angle=0):
    h = round(w * KOI.height / KOI.width)
    k = KOI.resize((w, h), Image.LANCZOS)
    if angle:
        k = k.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(k, (round(cx - k.width / 2), round(cy - k.height / 2)))


# ---------------- 图标 ----------------
def make_icon(size=512):
    W = H = size * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), radius=round(W * 0.225), fill=255)

    body = grad_v(W, H, (*LORANGE, 255), (*DORANGE, 255))
    body = Image.alpha_composite(body, grad_radial(W, H, (W * 0.5, H * 0.34),
                                                   (255, 214, 150, 90), (255, 255, 255, 0), W * 0.62))
    im.paste(body, (0, 0), mask)
    d = ImageDraw.Draw(im, "RGBA")

    # 金色内描边 + 顶部祥云
    d.rounded_rectangle((6 * S, 6 * S, W - 7 * S, H - 7 * S), radius=round(W * 0.215),
                        outline=(255, 231, 178, 150), width=3 * S)
    for cx, cy, sc in [(0.20, 0.17, 1.0), (0.80, 0.14, 0.72), (0.69, 0.26, 0.5)]:
        x, y, r = W * cx, H * cy, 16 * S * sc
        d.arc((x - r, y - r, x + r, y + r * 0.55), 190, 350, fill=(255, 245, 222, 110), width=3 * S)
        d.arc((x - r * 0.4, y - r * 1.1, x + r * 0.9, y + r * 0.3), 200, 340,
              fill=(255, 245, 222, 80), width=2 * S)

    # 三枚键帽：中间为待敲键（淡橘底＋橘边＋亮圈）
    ky, kh = H * 0.655, H * 0.145
    kw = W * 0.20
    for i, cx in enumerate((0.245, 0.5, 0.755)):
        x0, x1 = W * cx - kw / 2, W * cx + kw / 2
        if i == 1:
            keycap(d, (x0, ky, x1, ky + kh), fill=(255, 233, 209, 255),
                   edge=(*ORANGE, 255), glow=7 * S, radius=13 * S)
            d.rounded_rectangle((x0, ky, x1, ky + kh), radius=13 * S,
                                outline=(*ORANGE, 170), width=3 * S)
            d.ellipse((W * 0.5 - 6 * S, ky + kh / 2 - 6 * S, W * 0.5 + 6 * S, ky + kh / 2 + 6 * S),
                      fill=(*DORANGE, 150))
        else:
            keycap(d, (x0, ky, x1, ky + kh), radius=13 * S)
            d.ellipse((W * cx - 3 * S, ky + kh / 2 - 3 * S, W * cx + 3 * S, ky + kh / 2 + 3 * S),
                      fill=(190, 178, 164, 130))

    # 水波与涟漪
    for i, (yy, al, wd) in enumerate([(0.855, 120, 3), (0.895, 85, 2)]):
        wave(d, H * yy, W * 0.13, W * 0.87, 5 * S, (255, 248, 230, al), wd * S, phase=i)
    ripple(d, W * 0.5, H * 0.80, W * 0.20, (255, 248, 230, 100), 3 * S)
    ripple(d, W * 0.5, H * 0.80, W * 0.29, (255, 248, 230, 60), 2 * S)

    # 跃鲤（与游戏内同一条）
    paste_koi(im, W * 0.5, H * 0.425, round(W * 0.70), angle=-6)
    d = ImageDraw.Draw(im, "RGBA")
    droplets(d, [(W * .26, H * .60, 5 * S), (W * .30, H * .66, 3 * S), (W * .74, H * .63, 4 * S),
                 (W * .79, H * .58, 3 * S), (W * .68, H * .70, 2 * S)], (255, 252, 242, 225))

    return im.resize((size, size), Image.LANCZOS)


# ---------------- 首页封面 ----------------
def make_cover(w=1200, h=560):
    W, H = w * S, h * S
    im = grad_v(W, H, (*CREAM, 255), (253, 235, 213, 255))
    im = Image.alpha_composite(im, grad_radial(W, H, (W * 0.70, H * 0.42),
                                                (255, 224, 178, 150), (255, 255, 255, 0), W * 0.45))
    d = ImageDraw.Draw(im, "RGBA")

    # 远山剪影（国风层次）
    d.polygon([(W * .38, H * .72), (W * .50, H * .38), (W * .60, H * .58),
               (W * .69, H * .34), (W * .84, H * .72)], fill=(214, 226, 206, 120))
    d.polygon([(W * .55, H * .74), (W * .70, H * .46), (W * .79, H * .60),
               (W * .90, H * .42), (W, H * .74)], fill=(198, 216, 194, 120))

    # 祥云纹
    for cx, cy, sc in [(.62, .18, 1.0), (.88, .27, .72), (.45, .14, .55)]:
        x, y, r = W * cx, H * cy, 26 * S * sc
        d.arc((x - r, y - r, x + r, y + r * .5), 190, 350, fill=(*DORANGE, 60), width=3 * S)
        d.arc((x - r * .4, y - r * 1.1, x + r, y + r * .2), 200, 340,
              fill=(*DORANGE, 42), width=2 * S)

    # 水面横向波纹
    for i in range(5):
        yy = H * (.76 + i * .045)
        wave(d, yy, W * .36, W * .99, (5 + i) * S, (205, 178, 140, 90 - i * 12), 2 * S, phase=i * .8)

    # 键帽组（右侧，呼应待敲键）
    ky, kh, kw = H * .605, H * .135, W * .115
    for i, cx in enumerate((.53, .665, .80)):
        x0, x1 = W * cx - kw / 2, W * cx + kw / 2
        if i == 1:
            keycap(d, (x0, ky, x1, ky + kh), fill=(255, 233, 209, 255),
                   edge=(*ORANGE, 255), glow=8 * S, radius=12 * S)
            d.ellipse((W * cx - 6 * S, ky + kh / 2 - 6 * S, W * cx + 6 * S, ky + kh / 2 + 6 * S),
                      fill=(*DORANGE, 140))
        else:
            keycap(d, (x0, ky, x1, ky + kh), radius=12 * S)

    # 涟漪 + 跃鲤
    ripple(d, W * .665, H * .79, W * .16, (214, 176, 122, 120), 3 * S)
    ripple(d, W * .665, H * .79, W * .235, (214, 176, 122, 70), 2 * S)
    paste_koi(im, W * .72, H * .39, round(W * .355), angle=-8)

    d = ImageDraw.Draw(im, "RGBA")
    droplets(d, [(W * .55, H * .55, 6 * S), (W * .58, H * .62, 4 * S), (W * .88, H * .57, 5 * S),
                 (W * .91, H * .51, 3 * S), (W * .83, H * .66, 3 * S), (W * .62, H * .50, 3 * S)],
             (255, 255, 255, 235))
    # 金色飘点
    for x, y, r in [(.40, .30, 3), (.47, .20, 2), (.93, .16, 3), (.36, .52, 2), (.96, .60, 2)]:
        d.ellipse((W * x - r * S, H * y - r * S, W * x + r * S, H * y + r * S),
                  fill=(*GOLD, 170))

    return im.resize((w, h), Image.LANCZOS)


if __name__ == "__main__":
    icon = make_icon(512)
    icon.save(os.path.join(OUT, "icon.png"))
    icon.resize((64, 64), Image.LANCZOS).save(os.path.join(OUT, "favicon.png"))
    make_cover().save(os.path.join(OUT, "cover.png"))
    for f in ("icon.png", "favicon.png", "cover.png"):
        p = os.path.join(OUT, f)
        print(f, Image.open(p).size, os.path.getsize(p), "bytes")
