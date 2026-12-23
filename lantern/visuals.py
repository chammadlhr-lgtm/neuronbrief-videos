"""Still-image scene renderers for The Lantern Files (PIL). Each returns a PIL image
of size BIG (slightly larger than 1080p so the encoder can drift a camera over it)."""
import math, random, textwrap, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 1920, 1080
BIG = (2016, 1134)          # 5% larger for slow camera drift; keep content 200px+ from edges
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
BG = (11, 13, 16)
AMBER = (242, 169, 59)
PAPER = (222, 210, 184)
INK = (38, 30, 24)
WHITE = (236, 230, 218)
RED = (168, 52, 44)
GREY = (150, 146, 138)


@functools.lru_cache(None)
def font(name, size):
    files = {"title": "oswald-latin-700-normal.ttf", "head": "oswald-latin-500-normal.ttf",
             "type": "special-elite-latin-400-normal.ttf", "serif": "eb-garamond-latin-400-normal.ttf",
             "serifi": "eb-garamond-latin-400-italic.ttf", "serifb": "eb-garamond-latin-700-normal.ttf",
             "sans": "inter-latin-400-normal.ttf", "sansb": "inter-latin-800-normal.ttf"}
    return ImageFont.truetype(F + files[name], size)


def _noise(size, scale, seed):
    rng = np.random.default_rng(seed)
    w, h = size
    small = rng.random((max(2, h // scale), max(2, w // scale))) * 255
    im = Image.fromarray(small.astype(np.uint8)).resize(size, Image.BICUBIC)
    return im.filter(ImageFilter.GaussianBlur(scale / 3))


def atmosphere(seed=0, glow=(0.72, 0.38), tint=AMBER, strength=1.0):
    """Dark foggy background with a warm lantern glow and vignette."""
    w, h = BIG
    fog = ImageChops.add(_noise(BIG, 160, seed), _noise(BIG, 40, seed + 1), scale=2.0)
    fog = np.asarray(fog, dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    gx, gy = glow[0] * w, glow[1] * h
    d = np.sqrt(((xx - gx) / w) ** 2 + ((yy - gy) / h) ** 2)
    g = np.exp(-(d / 0.33) ** 2) * strength
    vign = 1 - np.clip(np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.62)) ** 2), 0, 1) ** 2.2 * 0.85
    base = np.array(BG, np.float32)[None, None, :] / 255
    fogc = np.array([0.30, 0.33, 0.38], np.float32)[None, None, :]
    img = base + fog[..., None] * fogc * 0.22
    img = img + g[..., None] * (np.array(tint, np.float32)[None, None, :] / 255) * 0.42
    img = img * vign[..., None]
    grain = np.random.default_rng(seed + 7).normal(0, 0.012, (h, w, 1)).astype(np.float32)
    img = np.clip(img + grain, 0, 1)
    return Image.fromarray((img * 255).astype(np.uint8))


def _center_text(d, y, text, f, fill, w=BIG[0], spacing=0):
    if spacing:
        total = sum(d.textlength(c, font=f) for c in text) + spacing * (len(text) - 1)
        x = (w - total) / 2
        for c in text:
            d.text((x, y), c, font=f, fill=fill)
            x += d.textlength(c, font=f) + spacing
        return
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


def _wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


def _fit_lines(d, text, fname, maxw, maxlines, start, minsize=36):
    size = start
    while size > minsize:
        f = font(fname, size)
        lines = _wrap(d, text, f, maxw)
        if len(lines) <= maxlines:
            return f, lines
        size -= 4
    f = font(fname, minsize)
    return f, _wrap(d, text, f, maxw)


def brand_mark(img, alpha=170):
    d = ImageDraw.Draw(img, "RGBA")
    f = font("head", 30)
    d.text((210, 130), "THE LANTERN FILES", font=f, fill=(*AMBER, alpha))
    return img


def scene_title(title, subtitle, seed=1):
    img = atmosphere(seed, glow=(0.5, 0.42), strength=1.25)
    d = ImageDraw.Draw(img)
    _center_text(d, 330, "THE LANTERN FILES", font("head", 40), AMBER, spacing=10)
    f, lines = _fit_lines(d, title.upper(), "title", 1700, 2, 150)
    y = 420
    for ln in lines:
        _center_text(d, y, ln, f, WHITE); y += f.size * 1.1
    if subtitle:
        fs, sl = _fit_lines(d, subtitle, "serifi", 1500, 2, 58)
        y += 70
        for ln in sl:
            _center_text(d, y, ln, fs, (210, 200, 182)); y += fs.size * 1.2
    return img


ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def scene_chapter(num, title, seed=2):
    img = atmosphere(seed, glow=(0.5, 0.5), strength=0.8)
    d = ImageDraw.Draw(img)
    label = f"CHAPTER {ROMAN[num] if num < len(ROMAN) else num}"
    _center_text(d, 430, label, font("type", 48), AMBER, spacing=6)
    d.line([(BIG[0] / 2 - 120, 505), (BIG[0] / 2 + 120, 505)], fill=(*AMBER,), width=2)
    f, lines = _fit_lines(d, title.upper(), "title", 1700, 2, 120)
    y = 540
    for ln in lines:
        _center_text(d, y, ln, f, WHITE); y += f.size * 1.1
    return img


@functools.lru_cache(None)
def _world():
    import geopandas as gpd, warnings
    warnings.filterwarnings("ignore")
    return gpd.read_file(gpd.datasets.get_path("naturalearth_lowres"))


def scene_map(lat, lon, span, label, seed=3, extra=None):
    """span = degrees of longitude shown. extra = list of (lat, lon, label) secondary pins."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    w = _world()
    dpi = 100
    fig = plt.figure(figsize=(BIG[0] / dpi, BIG[1] / dpi), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1])
    fig.patch.set_facecolor("#0b0e13"); ax.set_facecolor("#0b0e13")
    span = max(span, 40.0)   # very small spans show only empty land or sea at this map resolution
    coslat = max(0.25, math.cos(math.radians(lat)))
    half_w = span / 2
    half_h = half_w * BIG[1] / BIG[0] * coslat
    ax.set_xlim(lon - half_w, lon + half_w)
    ax.set_ylim(lat - half_h, lat + half_h)
    ax.set_aspect("auto")
    w.plot(ax=ax, color="#1d232b", edgecolor="#4a5562", linewidth=1.1)
    ax.set_aspect("auto")
    ax.set_xlim(lon - half_w, lon + half_w)
    ax.set_ylim(lat - half_h * 0.85, lat + half_h * 1.15)
    # graticule
    step = 1 if span <= 12 else 5 if span <= 60 else 15
    for gx in np.arange(math.floor((lon - span) / step) * step, lon + span, step):
        ax.axvline(gx, color="#2a3440", lw=0.6, alpha=0.6)
    for gy in np.arange(math.floor((lat - span) / step) * step, lat + span, step):
        ax.axhline(gy, color="#2a3440", lw=0.6, alpha=0.6)
    for (plat, plon, plab) in (extra or []):
        ax.plot(plon, plat, "o", ms=10, color="#d9cdb3", mec="#0b0e13", mew=2, zorder=5)
        ax.annotate(plab.upper(), (plon, plat), xytext=(14, -6), textcoords="offset points",
                    color="#d9cdb3", fontsize=17, family="DejaVu Sans", zorder=6)
    for r, a in [(60, 0.08), (40, 0.15), (24, 0.3)]:
        ax.plot(lon, lat, "o", ms=r, color="#f2a93b", alpha=a, mew=0, zorder=6)
    ax.plot(lon, lat, "o", ms=13, color="#f2a93b", mec="#fff3dc", mew=2.5, zorder=7)
    ax.axis("off")
    fig.canvas.draw()
    img = Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB")
    plt.close(fig)
    img = img.resize(BIG)
    # vignette + label plate
    atm = atmosphere(seed, glow=(0.5, 0.5), strength=0.0)
    img = Image.blend(img, atm, 0.18)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, BIG[0], 300], fill=(8, 10, 13, 200))
    ns = "N" if lat >= 0 else "S"; ew = "E" if lon >= 0 else "W"
    coords = f"{abs(lat):.2f}° {ns}   {abs(lon):.2f}° {ew}"
    fc = font("type", 38)
    cx = BIG[0] - 220 - d.textlength(coords, font=fc)   # right-aligned inside the safe area
    maxw = cx - 60 - 220
    size = 64
    while size > 44 and d.textlength(label.upper(), font=font("title", size)) > maxw:
        size -= 2
    fl = font("title", size)
    if d.textlength(label.upper(), font=fl) <= maxw:
        d.text((220, 175 + (64 - size) * 0.6), label.upper(), font=fl, fill=WHITE)
        d.text((cx, 192), coords, font=fc, fill=AMBER)
    else:   # too long for one row next to the coordinates: coordinates go under the label
        fl, lines = _fit_lines(d, label.upper(), "title", BIG[0] - 440, 1, 64, 40)
        d.text((220, 160), lines[0], font=fl, fill=WHITE)
        d.text((222, 160 + fl.size * 1.25), coords, font=fc, fill=AMBER)
    return brand_mark(img)


def scene_fact(big, caption, seed=4):
    img = atmosphere(seed, glow=(0.3, 0.45), strength=0.9)
    d = ImageDraw.Draw(img)
    f, lines = _fit_lines(d, big, "title", 1650, 2, 260, 90)
    y = 330 if len(lines) == 1 else 250
    bottom = y
    for ln in lines:
        _center_text(d, y, ln, f, AMBER)
        bottom = max(bottom, y + d.textbbox((0, 0), ln, font=f)[3])   # real glyph bottom incl. descenders
        y += f.size * 1.05
    fs, sl = _fit_lines(d, caption, "serif", 1500, 3, 64)
    y = max(y, bottom) + 40
    for ln in sl:
        _center_text(d, y, ln, fs, WHITE); y += fs.size * 1.25
    return brand_mark(img)


def _paper(size, seed):
    w, h = size
    n = np.asarray(_noise(size, 60, seed), np.float32) / 255
    n2 = np.asarray(_noise(size, 8, seed + 3), np.float32) / 255
    base = np.array(PAPER, np.float32)[None, None, :]
    img = base * (0.86 + 0.10 * n[..., None] + 0.05 * n2[..., None])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    edge = np.clip(np.minimum.reduce([xx, yy, w - xx, h - yy]) / 60, 0, 1)
    img = img * (0.75 + 0.25 * edge[..., None])
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def scene_doc(heading, lines, seed=5, stamp=None):
    img = atmosphere(seed, glow=(0.5, 0.3), strength=0.7)
    pw, ph = 1250, 900
    paper = _paper((pw, ph), seed)
    d = ImageDraw.Draw(paper)
    d.text((90, 80), heading.upper(), font=font("type", 52), fill=INK)
    d.line([(90, 160), (pw - 90, 160)], fill=(*INK,), width=3)
    y = 200
    ft = font("type", 40)
    for ln in lines:
        for wl in _wrap(d, ln, ft, pw - 180):
            if y > ph - 120:
                break
            d.text((90, y), wl, font=ft, fill=INK); y += 56
        y += 18
    if stamp:
        st = Image.new("RGBA", (560, 150), (0, 0, 0, 0))
        sd = ImageDraw.Draw(st)
        sd.rectangle([6, 6, 553, 143], outline=(*RED, 210), width=8)
        _center_text(sd, 30, stamp.upper(), font("title", 76), (*RED, 210), w=560)
        st = st.rotate(-9, expand=True, resample=Image.BICUBIC)
        paper.paste(st, (pw - st.width - 40, ph - st.height - 30), st)
    rng = random.Random(seed)
    paper = paper.convert("RGBA").rotate(rng.uniform(-2.5, 2.5), expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", paper.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), mask=paper.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(25))
    x, y = (BIG[0] - paper.width) // 2, (BIG[1] - paper.height) // 2 + 20
    img.paste(shadow, (x + 25, y + 35), shadow)
    img.paste(paper, (x, y), paper)
    return img


def scene_quote(text, who, seed=6):
    img = atmosphere(seed, glow=(0.75, 0.3), strength=0.8)
    d = ImageDraw.Draw(img)
    d.text((240, 190), "“", font=font("serifb", 260), fill=AMBER)
    f, lines = _fit_lines(d, text, "serifi", 1380, 5, 80, 46)
    y = 420 - len(lines) * f.size * 0.45
    for ln in lines:
        d.text((300, y), ln, font=f, fill=WHITE); y += f.size * 1.25
    if who:
        d.text((300, y + 40), "— " + who, font=font("type", 40), fill=AMBER)
    return brand_mark(img)


def scene_timeline(items, seed=7):
    """items: list of (date, text)"""
    img = atmosphere(seed, glow=(0.5, 0.6), strength=0.6)
    d = ImageDraw.Draw(img)
    n = len(items)
    x0, x1, y = 340, BIG[0] - 340, BIG[1] // 2 + 10
    d.line([(x0 - 60, y), (x1 + 60, y)], fill=(*GREY,), width=3)
    for i, (date, text) in enumerate(items):
        x = x0 + (x1 - x0) * (i / (n - 1) if n > 1 else 0.5)
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=AMBER, outline=WHITE, width=3)
        fd = font("title", 46)
        tw = d.textlength(date.upper(), font=fd)
        up = i % 2 == 0
        dy = y - 150 if up else y + 50
        d.text((x - tw / 2, dy), date.upper(), font=fd, fill=AMBER)
        ft = font("serif", 38)
        lines = _wrap(d, text, ft, 330)[:3]
        ty = dy + 62 if not up else dy - 52 * len(lines) - 8 + 0
        if up:
            ty = dy - 52 * len(lines) - 6
        for ln in lines:
            lw = d.textlength(ln, font=ft)
            d.text((x - lw / 2, ty), ln, font=ft, fill=WHITE); ty += 52
    return brand_mark(img)


def scene_list(heading, items, highlight=None, seed=8):
    img = atmosphere(seed, glow=(0.2, 0.5), strength=0.7)
    d = ImageDraw.Draw(img)
    d.text((230, 190), heading.upper(), font=font("title", 76), fill=WHITE)
    d.line([(232, 292), (700, 292)], fill=AMBER, width=4)
    y = 330
    n = len(items)
    size = 58 if n <= 5 else 48 if n <= 7 else 40
    for i, it in enumerate(items, 1):
        on = highlight is None or highlight == i
        col = WHITE if on else (110, 106, 100)
        numc = AMBER if on else (110, 90, 60)
        d.text((240, y), f"{i:02d}", font=font("type", size), fill=numc)
        d.text((360, y - 4), it, font=font("serif", size + 6), fill=col)
        y += size * (1.65 if n <= 7 else 1.45)
    return brand_mark(img)


def scene_atmos(word, seed=9):
    rng = random.Random(seed)
    img = atmosphere(seed, glow=(rng.uniform(0.25, 0.75), rng.uniform(0.3, 0.6)), strength=1.0)
    d = ImageDraw.Draw(img)
    if word:
        f = font("type", 46)
        d.text((220, BIG[1] - 260), word.upper(), font=f, fill=(*AMBER,))
    return brand_mark(img)


def scene_image(path, caption="", credit="", seed=10):
    """A real picture (public domain or licensed, saved under art/): sharp photo framed over
    a blurred, darkened copy of itself, warm grade, caption and credit line."""
    from PIL import ImageEnhance, ImageOps
    base = os.path.dirname(os.path.abspath(__file__))
    src = Image.open(path if os.path.isabs(path) else os.path.join(base, path)).convert("RGB")
    bg = ImageOps.fit(src, BIG, Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.35)
    img = bg
    maxw, maxh = 1500, 740
    s = min(maxw / src.width, maxh / src.height)
    ph = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
    ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(0.8)).enhance(1.08)
    a = np.asarray(ph).astype(np.float32) * np.array([1.05, 0.96, 0.82], np.float32)
    ph = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    x, y = (BIG[0] - ph.width) // 2, 100 + (maxh - ph.height) // 2
    sh = Image.new("RGBA", (ph.width + 60, ph.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([30, 30, ph.width + 30, ph.height + 30], fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.paste(sh, (x - 20, y - 14), sh)
    img.paste(ph, (x, y))
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + ph.width - 1, y + ph.height - 1], outline=(236, 230, 218), width=3)
    cx = (BIG[0] - 1500) // 2 if ph.width < 900 else x
    cy = y + ph.height + 22
    if caption:
        f = font("head", 42)
        for ln in _wrap(d, caption.upper(), f, 1500)[:2]:
            tw = d.textlength(ln, font=f)
            d.text(((BIG[0] - tw) / 2, cy), ln, font=f, fill=AMBER); cy += 50
    if credit:
        f = font("sans", 22)
        tw = d.textlength(credit, font=f)
        d.text(((BIG[0] - tw) / 2, cy + 4), credit, font=f, fill=(190, 182, 170))
    brand_mark(img)
    return img
