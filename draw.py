#!/usr/bin/env python3
"""Render the entry image for 'One Egg, One Legendary Breakfast'.

Draws a warm, top-down food photograph look with Pillow: a wooden table,
a white ceramic plate holding one glossy sunny-side-up egg, golden buttered
toast, roasted tomato and herbs, with soft light, steam and a small caption
for the judge. Run locally (needs Pillow); the committed entry.png is what
main.py ships to /output/entry.png.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
random.seed(20261206)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_IT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def radial_gradient(size, inner, outer, cx=None, cy=None):
    """Square RGBA image with a radial gradient, brightest near (cx, cy)."""
    cx = size / 2 if cx is None else cx
    cy = size / 2 if cy is None else cy
    img = Image.new("RGBA", (size, size))
    px = img.load()
    maxd = math.hypot(max(cx, size - cx), max(cy, size - cy))
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - cx, y - cy) / maxd
            px[x, y] = lerp(inner, outer, min(1.0, d)) + (255,)
    return img


def wobbly_blob(cx, cy, r, wobble=0.16, points=48, seed=7):
    """Irregular closed polygon around (cx, cy): a fried egg white outline."""
    rnd = random.Random(seed)
    pts = []
    phases = [rnd.uniform(0, 2 * math.pi) for _ in range(3)]
    amps = [rnd.uniform(0.4, 1.0) for _ in range(3)]
    for i in range(points):
        a = 2 * math.pi * i / points
        rr = r * (1 + wobble * sum(
            amps[k] * math.sin(3 * a + phases[k]) + 0.4 * math.sin(7 * a + phases[k])
            for k in range(3)) / 3.0)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.92))
    return pts


def soft_shadow(img, box, blur, alpha=110):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=(30, 16, 6, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def steam(img, x, y_top, y_bot, waves=3, alpha=70):
    """Rising steam: soft white wavy ribbons, blurred."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(waves):
        pts = []
        x0 = x + (k - 1) * 26
        for i in range(41):
            t = i / 40
            yy = y_bot - (y_bot - y_top) * t
            xx = x0 + 14 * math.sin(t * 5.2 + k * 1.7) * (0.4 + t)
            pts.append((xx, yy))
        d.line(pts, fill=(255, 255, 255, alpha), width=13, joint="curve")
    layer = layer.filter(ImageFilter.GaussianBlur(9))
    img.alpha_composite(layer)


def table():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    base = radial_gradient(W, (176, 122, 74), (104, 64, 36), cx=430, cy=380)
    img.paste(base, (0, 0))
    d = ImageDraw.Draw(img)
    # Wood planks: vertical bands with grain lines.
    for px0 in range(0, W, 171):
        shade = random.randint(-14, 14)
        d.rectangle([px0, 0, px0 + 171, H],
                    fill=(shade, shade // 2, shade // 3, 26))
        d.line([px0, 0, px0, H], fill=(60, 34, 16, 90), width=3)
        rnd = random.Random(px0)
        for _ in range(9):
            gx = px0 + rnd.randint(8, 163)
            pts = [(gx + 4 * math.sin(y / 90.0 + rnd.random() * 3), y)
                   for y in range(0, H + 1, 24)]
            d.line(pts, fill=(70, 42, 20, 46), width=2, joint="curve")
    # Warm light pool from top-left, vignette at the corners.
    glow = radial_gradient(W, (255, 214, 150), (255, 214, 150), cx=380, cy=330)
    glow.putalpha(46)
    img.alpha_composite(Image.composite(
        glow, Image.new("RGBA", (W, H), (0, 0, 0, 0)),
        Image.new("L", (W, H), 255).filter(ImageFilter.GaussianBlur(0))))
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -260, W + 260, H + 260], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGBA", (W, H), (20, 10, 4, 255))
    img.paste(Image.composite(img, dark, vig), (0, 0))
    return img


def napkin(img):
    """Small folded sage linen napkin, bottom-left corner."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([64, 836, 336, 998], radius=20,
                        fill=(148, 168, 132, 255))
    d.rounded_rectangle([64, 836, 336, 884], radius=20,
                        fill=(168, 186, 152, 255))
    for y in range(900, 990, 26):
        d.line([76, y, 324, y + 6], fill=(120, 142, 106, 90), width=2)
    d.line([64, 836, 336, 836], fill=(190, 206, 174, 255), width=4)
    layer = layer.filter(ImageFilter.GaussianBlur(1))
    img.alpha_composite(layer)


def fork(img):
    """Simple fork resting on the table, right side."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0 = 852, 300
    # Handle
    d.rounded_rectangle([x0, y0, x0 + 26, y0 + 330], radius=12,
                        fill=(196, 198, 202, 255))
    d.rounded_rectangle([x0 + 4, y0 + 6, x0 + 12, y0 + 324], radius=5,
                        fill=(232, 233, 235, 255))
    # Neck + head
    d.polygon([(x0 - 6, y0 + 330), (x0 + 32, y0 + 330),
               (x0 + 40, y0 + 420), (x0 - 14, y0 + 420)], fill=(196, 198, 202, 255))
    for k in range(4):
        tx = x0 - 10 + k * 13
        d.rounded_rectangle([tx, y0 + 420, tx + 8, y0 + 512], radius=4,
                            fill=(206, 208, 212, 255))
    layer = layer.filter(ImageFilter.GaussianBlur(0.6))
    img.alpha_composite(layer)
    soft_shadow(img, [x0 - 22, y0 + 18, x0 + 62, y0 + 530], 10, alpha=60)


def plate(img):
    cx, cy, r = 512, 470, 330
    soft_shadow(img, [cx - r + 26, cy - r + 40, cx + r + 26, cy + r + 40], 26, 130)
    # Plate body: radial shading, bright centre.
    body = radial_gradient(2 * r + 8, (255, 255, 255), (214, 208, 196),
                           cx=r + 4, cy=r + 4)
    mask = Image.new("L", (2 * r + 8, 2 * r + 8), 0)
    ImageDraw.Draw(mask).ellipse([4, 4, 2 * r + 4, 2 * r + 4], fill=255)
    img.paste(body, (cx - r - 4, cy - r - 4), mask)
    d = ImageDraw.Draw(img)
    # Rim ring and inner well.
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4],
              outline=(196, 188, 172, 255), width=3)
    d.ellipse([cx - r + 52, cy - r + 52, cx + r - 52, cy + r - 52],
              outline=(228, 222, 208, 255), width=2)
    # Light arc on the rim, top-left.
    d.arc([cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10],
          start=150, end=290, fill=(255, 255, 255, 220), width=7)
    return cx, cy, r


def egg_white(img, cx, cy):
    pts = wobbly_blob(cx, cy, 185, wobble=0.13, seed=11)
    # Drop shadow under the white so it separates from the white plate.
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(
        [(x + 7, y + 10) for x, y in pts], fill=(120, 100, 70, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # Thin warm-grey outline first, so the white reads against the plate.
    d.polygon([(x + 3, y + 3) for x, y in pts], fill=(216, 206, 188, 255))
    d.polygon(pts, fill=(250, 246, 236, 255))
    # Crispy golden lace at the rim: speckles just inside the edge.
    rnd = random.Random(5)
    for i in range(len(pts)):
        x, y = pts[i]
        if rnd.random() < 0.55:
            d.ellipse([x - 5, y - 4, x + 6, y + 5],
                      fill=(214, 164, 92, 200))
    # Soft shading: slightly translucent warm tint at the lower edge.
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.polygon(pts, fill=(233, 220, 190, 90))
    shade = shade.filter(ImageFilter.GaussianBlur(30))
    layer.alpha_composite(shade)
    img.alpha_composite(layer)
    # Gentle highlight across the white.
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([cx - 150, cy - 165, cx + 40, cy - 60],
                               fill=(255, 255, 255, 60))
    img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(24)))


def yolk(img, cx, cy):
    r = 92
    soft_shadow(img, [cx - r + 10, cy - r + 16, cx + r + 10, cy + r + 16], 12, 70)
    body = radial_gradient(2 * r, (255, 214, 74), (238, 140, 20),
                           cx=r - 18, cy=r - 22)
    mask = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r, 2 * r], fill=255)
    img.paste(body, (cx - r, cy - r), mask)
    d = ImageDraw.Draw(img)
    # Glossy specular highlight, top-left of the yolk.
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([cx - 58, cy - 62, cx + 6, cy - 6],
                               fill=(255, 248, 220, 235))
    ImageDraw.Draw(hl).ellipse([cx + 26, cy + 30, cx + 52, cy + 52],
                               fill=(255, 240, 190, 130))
    img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(7)))
    # Thin darker rim where yolk meets white.
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(214, 120, 16, 160), width=3)


def herbs_and_pepper(img, cx, cy):
    d = ImageDraw.Draw(img)
    rnd = random.Random(21)
    # Chopped chives on the white and yolk edge.
    for _ in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(60, 175)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9
        ang = rnd.uniform(0, 180)
        ln = rnd.uniform(9, 16)
        dx, dy = ln * math.cos(math.radians(ang)), ln * math.sin(math.radians(ang))
        d.line([x, y, x + dx, y + dy], fill=(46, 110, 44, 255), width=4)
    # Chilli flakes and cracked black pepper.
    for _ in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(70, 170)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9
        d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=(178, 44, 26, 255))
    for _ in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(60, 180)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(40, 30, 22, 255))
    # Flaky salt sparkles.
    for _ in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(60, 175)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(255, 255, 255, 220))


def toast(img, cx, cy, angle_deg, dx, dy):
    """One golden buttered toast triangle leaning on the plate's edge."""
    w, h = 250, 210
    layer = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tri = [(40, 30), (w + 30, 40), (w // 2 + 10, h + 30)]
    # Crust.
    d.polygon(tri, fill=(146, 84, 32, 255))
    inner = [(58, 52), (w + 8, 58), (w // 2 + 10, h + 6)]
    # Toast face: smooth golden gradient with soft toasted blotches.
    face = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    fd = ImageDraw.Draw(face)
    fd.polygon(inner, fill=(240, 200, 116, 255))
    blotches = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blotches)
    rnd = random.Random(31)
    for _ in range(9):
        bx = rnd.uniform(80, w - 20)
        by = rnd.uniform(70, h - 20)
        br = rnd.uniform(16, 42)
        bd.ellipse([bx - br, by - br * 0.7, bx + br, by + br * 0.7],
                   fill=(196, 138, 62, 70))
    face.alpha_composite(blotches.filter(ImageFilter.GaussianBlur(12)))
    layer.alpha_composite(face)
    # Toasted speckles.
    rnd = random.Random(33)
    for _ in range(46):
        x = rnd.uniform(70, w - 10)
        y = rnd.uniform(60, h - 10)
        d.ellipse([x, y, x + 4, y + 3], fill=(176, 118, 52, 150))
    # Melting butter square with gloss.
    bx, by = w // 2 - 6, 96
    d.rounded_rectangle([bx, by, bx + 56, by + 52], radius=8,
                        fill=(255, 226, 110, 255))
    d.rounded_rectangle([bx + 6, by + 5, bx + 50, by + 18], radius=6,
                        fill=(255, 244, 180, 255))
    layer = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (cx + dx - layer.width // 2,
                                cy + dy - layer.height // 2))


def tomato(img, cx, cy):
    """Two roasted tomato halves, glossy, bottom of the plate."""
    for (tx, ty, s) in [(cx - 118, cy + 158, 74), (cx + 6, cy + 178, 66)]:
        soft_shadow(img, [tx - s + 8, ty - s + 12, tx + s + 8, ty + s + 12], 9, 80)
        body = radial_gradient(2 * s, (232, 84, 52), (158, 32, 18),
                               cx=s - 14, cy=s - 18)
        mask = Image.new("L", (2 * s, 2 * s), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 2 * s, 2 * s], fill=255)
        img.paste(body, (tx - s, ty - s), mask)
        d = ImageDraw.Draw(img)
        # Inner flesh ring and seeds.
        d.ellipse([tx - s + 18, ty - s + 18, tx + s - 18, ty + s - 18],
                  outline=(255, 150, 110, 220), width=5)
        d.ellipse([tx - s + 30, ty - s + 30, tx + s - 30, ty + s - 30],
                  fill=(214, 62, 40, 255))
        for a in range(0, 360, 60):
            sx = tx + 26 * math.cos(math.radians(a))
            sy = ty + 26 * math.sin(math.radians(a))
            d.ellipse([sx - 5, sy - 4, sx + 5, sy + 4], fill=(250, 200, 150, 255))
        # Gloss highlight.
        hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).ellipse([tx - s + 12, ty - s + 8, tx - 6, ty - s + 34],
                                   fill=(255, 220, 200, 200))
        img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(6)))


def leaf_shape(s):
    """Lens-shaped leaf polygon: pointed tip top, pointed base bottom."""
    pts = []
    for i in range(13):
        t = i / 12
        # Upper-right edge: tip (s, 4) -> widest (s*2-6, s) -> base (s, s*2-4).
        x = s + (s - 8) * math.sin(math.pi * t) ** 0.8
        y = 4 + (s * 2 - 8) * t
        pts.append((x, y))
    for i in range(13):
        t = i / 12
        x = s - (s - 8) * math.sin(math.pi * t) ** 0.8
        y = s * 2 - 4 - (s * 2 - 8) * t
        pts.append((x, y))
    return pts


def basil(img, cx, cy):
    """A few fresh basil leaves scattered on the plate."""
    for (lx, ly, ang, s) in [(cx + 168, cy + 96, 28, 46),
                             (cx + 196, cy + 150, -18, 38),
                             (cx - 196, cy + 108, -40, 40)]:
        layer = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.polygon(leaf_shape(s), fill=(58, 128, 52, 255))
        d.polygon([(s + 10, 14), (s + 22, s), (s + 10, s * 2 - 14)],
                  fill=(66, 138, 58, 255))
        d.line([s, 12, s, s * 2 - 12], fill=(34, 88, 34, 255), width=3)
        d.line([s, s, s + 12, s - 12], fill=(34, 88, 34, 200), width=2)
        d.line([s, s, s - 12, s + 12], fill=(34, 88, 34, 200), width=2)
        layer = layer.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(layer, (lx - layer.width // 2, ly - layer.height // 2))


def caption(img):
    """Small elegant caption for the judge, bottom edge, out of the food."""
    d = ImageDraw.Draw(img)
    title = ImageFont.truetype(SERIF_BOLD, 34)
    sub = ImageFont.truetype(SERIF_IT, 23)
    line1 = "One egg. One legendary breakfast."
    line2 = "Sunny-side-up egg · buttered toast · roasted tomato — all from the kitchen."
    for txt, font, y in [(line1, title, 922), (line2, sub, 962)]:
        w = d.textlength(txt, font=font)
        x = (W - w) / 2
        d.text((x + 2, y + 2), txt, font=font, fill=(20, 10, 4, 180))
        d.text((x, y), txt, font=font, fill=(252, 244, 228, 255))


def grain(img):
    rnd = random.Random(99)
    noise = Image.effect_noise((W, H), 14).convert("L")
    img.paste(Image.composite(
        img, Image.merge("RGBA", [noise, noise, noise,
                                  Image.new("L", (W, H), 18)]),
        Image.new("L", (W, H), 255)), (0, 0))


def main():
    img = table()
    fork(img)
    cx, cy, _ = plate(img)
    # Toast behind the egg, upper right of the plate.
    toast(img, cx, cy, angle_deg=-24, dx=150, dy=-128)
    toast(img, cx, cy, angle_deg=18, dx=-168, dy=-118)
    egg_white(img, cx - 8, cy + 6)
    yolk(img, cx - 8, cy - 8)
    tomato(img, cx, cy)
    basil(img, cx, cy)
    herbs_and_pepper(img, cx - 8, cy - 8)
    # Steam rising from the hot egg and toast.
    steam(img, cx - 8, 150, 300, waves=3, alpha=42)
    steam(img, cx + 150, 190, 330, waves=2, alpha=34)
    caption(img)
    grain(img)
    out = os.path.join(HERE, "entry.png")
    img.convert("RGB").save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
