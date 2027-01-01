"""Shared Neuron Brief Shorts engine, so a run only writes the topic's own drawings (saves tokens).

A run writes a small scene file outside the repo, e.g. /tmp/today.py:

    import sys; sys.path.insert(0, "shorts"); import kit
    from kit import W, H, AMBER, CYAN, GREEN, RED, WHITE, font, text, kinetic
    TOPIC = "ROBOT HANDS"
    BEATS = ["First spoken sentence (the hook).", "Second beat.", ...]
    def cover(img, d):  ...draw the poster (frame 0) between y 290 and 1540, x 60-940...
    def scene(i, img, d, t, dur):  ...draw beat i; t = seconds since the beat started...
    kit.make(TOPIC, BEATS, cover, scene, "/tmp/out.mp4")

kit does: Kokoro voice (am_puck, 1.05), trimming, 0.15 s gaps, -14 LUFS, channel background, stars,
progress bar, label, beat fade-out, 1080x1920 30 fps render in parallel chunks, mux.
Preview without voice or full render:  kit.preview(TOPIC, cover, scene, "/tmp/p.png", beats=6)
"""
import math, os, random, re, subprocess, tempfile
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
AMBER, CYAN, GREEN, RED, WHITE, MUTED = "#ffc94d", "#5ce1e6", "#6ee796", "#ff6b6b", "#ffffff", "#aab9d7"
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

_FONTS = ["/usr/share/fonts/opentype/inter/Inter-{}.otf", "/usr/share/fonts/truetype/inter/Inter-{}.ttf",
          os.path.expanduser("~/.cache/shorts/Inter-{}.ttf")]
_cache = {}


def font(size, weight="Black"):
    if (size, weight) not in _cache:
        for pat in _FONTS + ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
            p = pat.format(weight)
            if os.path.exists(p):
                _cache[size, weight] = ImageFont.truetype(p, size)
                break
        else:
            raise RuntimeError("no font found; download Inter to ~/.cache/shorts/")
    return _cache[size, weight]


def text(d, xy, s, size, fill=WHITE, weight="Black", anchor="la", stroke=0, max_width=None):
    """Text with the channel's soft shadow. max_width shrinks the size until it fits."""
    while max_width and size > 20 and d.textlength(s, font=font(size, weight)) + 2 * stroke > max_width:
        size -= 4
    f = font(size, weight)
    d.text((xy[0] + 4, xy[1] + 5), s, font=f, fill=(0, 0, 0, 115), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 115))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill="#05060f")
    return size


def kinetic(img, t, lines, top=400, x=80, width=820):
    """lines = [(text, size, colour), ...] sliding up 50 px and fading in, 0.12 s apart."""
    y = top
    for n, (s, size, colour) in enumerate(lines):
        k = min(1.0, max(0.0, (t - 0.12 * n) / 0.3))
        if k > 0:
            layer = Image.new("RGBA", (W, H))
            size = text(ImageDraw.Draw(layer), (x, y + int(50 * (1 - k) ** 3)), s, size, colour, max_width=width)
            if k < 1:
                layer.putalpha(layer.getchannel("A").point(lambda a: int(a * k)))
            img.alpha_composite(layer)
        y += int(size * 1.18)


def _background():
    top, bottom = np.array([8, 10, 28]), np.array([18, 12, 48])
    a = top + (bottom - top) * (np.linspace(0, 1, H)[:, None, None])
    a = np.repeat(a, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    for cx, cy, r, col in [(180, 420, 760, (60, 30, 110)), (920, 1450, 820, (20, 60, 110))]:
        g = np.clip(1 - np.hypot(xx - cx, yy - cy) / r, 0, 1)[..., None] ** 2
        a = a + (np.array(col) - a) * g
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


_rng = random.Random(7)
_STARS = [(_rng.random() * W, _rng.random() * H, _rng.choice([1, 1, 2, 2, 3]), _rng.random() * 6.28, _rng.uniform(6, 22)) for _ in range(240)]
_BG = None


def frame(t, total, topic, draw):
    global _BG
    _BG = _BG or _background()
    img = _BG.copy()
    chrome = Image.new("RGBA", (W, H))           # see-through things are drawn on a layer, then blended
    d = ImageDraw.Draw(chrome)
    for x, y, r, phase, speed in _STARS:
        yy = (y + speed * t) % H
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 255, 255, int(70 + 60 * math.sin(phase + t * 2))))
    d.rounded_rectangle((80, 150, 1000, 162), 6, fill=(255, 255, 255, 40))
    d.rounded_rectangle((80, 150, 80 + max(12, int(920 * min(1, t / total))), 162), 6, fill=AMBER)
    d.text((80, 190), "AI EXPLAINED · " + topic.upper(), font=font(34, "SemiBold"), fill=MUTED)
    img.alpha_composite(chrome)
    layer = Image.new("RGBA", (W, H))
    draw(layer, ImageDraw.Draw(layer))
    img.alpha_composite(layer)
    return img


def _beat_at(t, starts):
    return max(0, sum(1 for s in starts if s <= t) - 1)


def _render_frame(t, total, topic, cover, scene, starts):
    i = _beat_at(t, starts)
    end = starts[i + 1] if i + 1 < len(starts) else total
    if i == 0:                                   # the poster holds still for the whole first beat
        return frame(t, total, topic, cover)
    img = frame(t, total, topic, lambda *_: None)
    layer = Image.new("RGBA", (W, H))
    scene(i, layer, ImageDraw.Draw(layer), t - starts[i], end - starts[i])
    left = end - t
    if i + 1 < len(starts) and left < 0.2:
        layer.putalpha(layer.getchannel("A").point(lambda a: int(a * max(0, left) / 0.2)))
    img.alpha_composite(layer)
    return img


_job = None


def _chunk(rng):
    first, last, path = rng
    total, topic, cover, scene, starts = _job
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(first, last):
        p.stdin.write(_render_frame(n / FPS, total, topic, cover, scene, starts).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed on " + path)


def voice(beats, out_wav, max_seconds=75):
    """Returns (start time of each beat, end of the last beat). Writes a -14 LUFS WAV."""
    import urllib.request, soundfile as sf
    from kokoro_onnx import Kokoro
    home = os.path.expanduser("~/.cache/shorts/")
    os.makedirs(home, exist_ok=True)
    for name in ["kokoro-v1.0.onnx", "voices-v1.0.bin"]:
        if not os.path.exists(home + name):
            urllib.request.urlretrieve(MODEL_URL + name, home + name + ".part")
            os.replace(home + name + ".part", home + name)
    k = Kokoro(home + "kokoro-v1.0.onnx", home + "voices-v1.0.bin")
    clips = []
    for beat in beats:
        a, rate = k.create(beat, voice="am_puck", speed=1.05, lang="en-us")
        loud = np.where(np.abs(a) > 0.01)[0]
        clips.append(a[max(0, loud[0] - 400):loud[-1] + 800] if len(loud) else a)
    gap = np.zeros(int(0.15 * rate), dtype=clips[0].dtype)
    starts, t, parts = [], 0.0, []
    for c in clips:
        starts.append(t)
        parts += [c, gap]
        t += (len(c) + len(gap)) / rate
    end = t - 0.15
    if end > max_seconds:
        raise RuntimeError(f"voice is {end:.0f} s (limit {max_seconds}): shorten the script")
    raw = out_wav + ".raw.wav"
    sf.write(raw, np.concatenate(parts), rate)
    target = "loudnorm=I=-14:TP=-1.5:LRA=11"
    log = subprocess.run(["ffmpeg", "-i", raw, "-af", target + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = dict(re.findall(r'"(input_i|input_tp|input_lra|input_thresh)"\s*:\s*"([-\d.]+)"', log))
    second = target + ":linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}".format(**m)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", second, "-ar", "48000", out_wav], check=True)
    os.remove(raw)
    return starts, end


def render(topic, starts, total, cover, scene, wav, out, workers=2):
    global _job
    _job = (total, topic, cover, scene, starts)
    with tempfile.TemporaryDirectory() as tmp:
        n = int(total * FPS)
        cuts = [n * i // workers for i in range(workers + 1)]
        parts = [(cuts[i], cuts[i + 1], f"{tmp}/{i}.mp4") for i in range(workers)]
        with Pool(workers) as pool:              # fork: the scene file's functions are inherited
            pool.map(_chunk, parts)
        with open(f"{tmp}/list.txt", "w") as f:
            f.writelines(f"file '{p[2]}'\n" for p in parts)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                        "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)


def make(topic, beats, cover, scene, out, max_seconds=75):
    wav = os.path.splitext(out)[0] + ".wav"
    starts, end = voice(beats, wav, max_seconds)
    render(topic, starts, end + 1.2, cover, scene, wav, out)
    frame(0, end + 1.2, topic, cover).convert("RGB").save(os.path.splitext(out)[0] + ".cover.png")
    mb = os.path.getsize(out) / 1e6
    print(f"{out}: {end + 1.2:.1f} s, {mb:.1f} MB, cover {os.path.splitext(out)[0]}.cover.png")
    if mb > 40:
        raise RuntimeError("over 40 MB")


def preview(topic, cover, scene, out, beats=6):
    """One sheet to check with a single Read: the cover and the other beats, 1.5 s in."""
    shots = [frame(0, 60, topic, cover)] + [frame(4.0 * i, 4.0 * beats, topic, lambda img, d, i=i: scene(i, img, d, 1.5, 3.0)) for i in range(1, beats)]
    cols = min(4, len(shots))
    sheet = Image.new("RGB", (360 * cols, 640 * math.ceil(len(shots) / cols)))
    for n, s in enumerate(shots):
        sheet.paste(s.convert("RGB").resize((360, 640)), (360 * (n % cols), 640 * (n // cols)))
    sheet.save(out)
