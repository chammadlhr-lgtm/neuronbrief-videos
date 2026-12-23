"""Thumbnails + channel branding for The Lantern Files."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import visuals as V


def _lantern(size, glow=True):
    """Simple vector lantern icon drawn with PIL at 4x then downsampled."""
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    if glow:
        g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for r, a in [(0.34, 40), (0.28, 70), (0.22, 110)]:
            gd.ellipse([c - r * S, c * 1.08 - r * S, c + r * S, c * 1.08 + r * S], fill=(*V.AMBER, a))
        g = g.filter(ImageFilter.GaussianBlur(S * 0.06))
        im = Image.alpha_composite(im, g); d = ImageDraw.Draw(im)
    lw = int(S * 0.028)
    col = (236, 230, 218, 255)
    # handle ring
    d.arc([c - S * 0.09, S * 0.13, c + S * 0.09, S * 0.31], 180, 360, fill=col, width=lw)
    # cap
    d.polygon([(c - S * 0.17, S * 0.33), (c + S * 0.17, S * 0.33), (c + S * 0.11, S * 0.25), (c - S * 0.11, S * 0.25)], fill=col)
    # glass body
    d.rounded_rectangle([c - S * 0.15, S * 0.34, c + S * 0.15, S * 0.74], radius=S * 0.05, outline=col, width=lw)
    # flame
    flame = [(c, S * 0.43), (c + S * 0.055, S * 0.56), (c + S * 0.04, S * 0.63), (c, S * 0.66),
             (c - S * 0.04, S * 0.63), (c - S * 0.055, S * 0.56)]
    d.polygon(flame, fill=(*V.AMBER, 255))
    d.ellipse([c - S * 0.018, S * 0.57, c + S * 0.018, S * 0.635], fill=(255, 240, 200, 255))
    # base
    d.rectangle([c - S * 0.19, S * 0.74, c + S * 0.19, S * 0.79], fill=col)
    return im.resize((size, size), Image.LANCZOS)


def _art_panel(img, art_path):
    """Story picture on the right ~60%, graded warm and dark, fading into the text side."""
    from PIL import ImageEnhance, ImageOps
    art = Image.open(art_path).convert("RGB")
    W, H = 1280, 720
    pw = 800
    art = ImageOps.fit(art, (pw, H), Image.LANCZOS, centering=(0.5, 0.45))
    art = ImageEnhance.Contrast(ImageEnhance.Color(art).enhance(0.75)).enhance(1.15)
    a = np.asarray(art).astype(np.float32) / 255
    warm = np.array([1.08, 0.92, 0.70], np.float32)
    a = np.clip(a * warm * 0.95, 0, 1)
    yy, xx = np.mgrid[0:H, 0:pw].astype(np.float32)
    vig = 1 - 0.55 * (((xx - pw * 0.55) / pw) ** 2 + ((yy - H * 0.5) / H) ** 2) * 1.6
    a = a * np.clip(vig, 0.25, 1)[..., None]
    art = Image.fromarray((a * 255).astype(np.uint8))
    mask = np.clip((xx - 40) / 330, 0, 1) ** 1.3
    img.paste(art, (W - pw, 0), Image.fromarray((mask * 255).astype(np.uint8)))
    return img


def thumbnail(hook, small="", seed=0, art=None):
    """1280x720 YouTube thumbnail: big hook words, red accent bar, and either a story
    picture (art = path to a public-domain/licensed image) or the lantern glow."""
    img = V.atmosphere(seed + 101, glow=(0.78, 0.45), strength=1.5).resize((1280, 720))
    if art:
        img = _art_panel(img, art)
        lan = _lantern(120, glow=True)
        img.paste(lan, (1150, 590), lan)
    else:
        lan = _lantern(520)
        img.paste(lan, (790, 120), lan)
    d = ImageDraw.Draw(img)
    if "/" in hook:
        lines = [x.strip().upper() for x in hook.split("/")]
    else:
        words = hook.upper().split()
        lines = [" ".join(words)] if len(words) <= 2 else [" ".join(words[:math.ceil(len(words) / 2)]), " ".join(words[math.ceil(len(words) / 2):])]
    size = 190
    while size > 80:
        f = V.font("title", size)
        if all(d.textlength(l, font=f) <= 760 for l in lines):
            break
        size -= 6
    y = 360 - len(lines) * size * 0.55
    for i, l in enumerate(lines):
        colr = V.AMBER if i == len(lines) - 1 else (245, 240, 230)
        for dx, dy in [(6, 6)]:
            d.text((60 + dx, y + dy), l, font=f, fill=(0, 0, 0))
        d.text((60, y), l, font=f, fill=colr); y += size * 1.02
    if small:
        y += 14
        d.rectangle([60, y + 24, 60 + d.textlength(small.upper(), font=V.font("head", 44)) + 40, y + 92], fill=V.RED)
        d.text((80, y + 30), small.upper(), font=V.font("head", 44), fill=(255, 245, 235))
    return img


def profile_pic():
    img = V.atmosphere(3, glow=(0.5, 0.52), strength=1.6).crop((300, 0, 1488, 1188)).resize((800, 800))
    lan = _lantern(560)
    img.paste(lan, (120, 70), lan)
    d = ImageDraw.Draw(img)
    f = V.font("head", 64)
    t = "LANTERN FILES"
    tw = d.textlength(t, font=f)
    d.text(((800 - tw) / 2, 640), t, font=f, fill=(236, 230, 218))
    return img


def banner():
    img = V.atmosphere(8, glow=(0.5, 0.5), strength=1.3)
    img = img.resize((2560, 1440))
    d = ImageDraw.Draw(img)
    # safe area 1546x423 centered
    lan = _lantern(330)
    img.paste(lan, (640, 555), lan)
    d.text((960, 560), "THE LANTERN FILES", font=V.font("title", 150), fill=(242, 236, 224))
    d.text((968, 745), "Real mysteries, told in full. A new case every day.", font=V.font("serifi", 56), fill=V.AMBER)
    return img


if __name__ == "__main__":
    import os
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand")
    os.makedirs(d, exist_ok=True)
    profile_pic().save(f"{d}/profile-picture.png")
    banner().save(f"{d}/channel-banner.png")
