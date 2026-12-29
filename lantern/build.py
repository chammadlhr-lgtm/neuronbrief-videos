"""The Lantern Files: turn an episode script into a finished long-form video.

Usage: python3 build.py episodes/01-dyatlov.txt [--stage tts|render|all]

Script format (one file per episode):
    TITLE: ...
    SUBTITLE: ...
    THUMB: 2-4 WORD HOOK | small line
    TAGS: comma, separated
    SOURCES: one per line after this header until a line with ---
    ---
    [title]
    Narration paragraph...
    [chapter: Title of chapter]
    [map: lat, lon, span | Label | lat2, lon2, Label2 ; ...]
    [fact: BIG | caption]
    [doc: Heading | line ; line ; line | STAMP]
    [quote: text | who]
    [timeline: date - text ; date - text]
    [list: Heading | item ; item ; item | highlight#]
    [atmos: keyword]
Each [tag] starts a new visual that stays up until the next tag.
"""
import os, re, sys, json, hashlib, subprocess, math, warnings
import numpy as np
import soundfile as sf

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.abspath(__file__))
MODELS = os.environ.get("LF_MODELS", os.path.join(ROOT, "models"))
sys.path.insert(0, ROOT)
import visuals as V

SR = 24000
FPS = 24
# Narrator voices rotate by episode number (owner, 23 Dec 2026: "change the voice every
# now and then, captivating and suspenseful"). A VOICE: line in the episode header or
# LF_VOICE overrides. British voices (bm_/bf_) are spoken with en-gb.
VOICE_POOL = ["am_fenrir", "bm_george", "af_heart", "am_michael"]  # ep 13 = am_fenrir
VOICE = os.environ.get("LF_VOICE", "am_michael")
SPEED = float(os.environ.get("LF_SPEED", "0.92"))
GAP_SENT, GAP_PARA, GAP_SCENE_BIG = 0.45, 1.0, 1.8
# Suspense pacing: short punchy lines are said a touch slower and followed by a
# longer beat; questions and paragraph-ending reveals get room to land.
GAP_SHORT, GAP_QUESTION, GAP_REVEAL, SHORT_WORDS, SHORT_SLOW = 0.85, 0.75, 1.15, 7, 0.93


def voice_for(meta, slug):
    if os.environ.get("LF_VOICE"):
        return os.environ["LF_VOICE"]
    if meta.get("voice"):
        return meta["voice"]
    m = re.match(r"(\d+)", slug)
    return VOICE_POOL[(int(m.group(1)) - 1) % len(VOICE_POOL)] if m else VOICE_POOL[0]


def pause_after(s, last_in_para):
    n = len(s.split())
    if s.rstrip("\"”’)").endswith("?"):
        return GAP_QUESTION
    if n <= SHORT_WORDS:
        return GAP_REVEAL if last_in_para else GAP_SHORT
    return GAP_SENT


def parse(path):
    raw = open(path, encoding="utf-8").read()
    head, body = raw.split("\n---\n", 1)
    meta, sources, in_src = {}, [], False
    for line in head.splitlines():
        if in_src:
            if line.strip():
                sources.append(line.strip())
            continue
        if line.startswith("SOURCES:"):
            in_src = True
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip()
    meta["sources"] = sources
    scenes = []
    for block in re.split(r"\n\s*\n", body.strip()):
        block = block.strip()
        while block.startswith("["):
            end = block.index("]")
            tag = block[1:end]
            name, _, arg = tag.partition(":")
            scenes.append({"type": name.strip().lower(), "arg": arg.strip(), "paras": []})
            block = block[end + 1:].strip()
        if block:
            if not scenes:
                scenes.append({"type": "atmos", "arg": "", "paras": []})
            scenes[-1]["paras"].append(" ".join(block.split()))
    return meta, scenes


ABBR = re.compile(r"(\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Mt|Capt|Lt|Col|Gen|Prof|No|vs|U\.S|D\.B|a\.m|p\.m|(?:^|\s|\.)[A-Z]))\.$")


def sentences(par):
    parts = re.split(r"(?<=[.!?])[\"”’)]?\s+(?=[A-Z0-9\"“‘(])", par)
    out = []
    for p in parts:
        if out and ABBR.search(out[-1]):
            out[-1] += " " + p
        else:
            out.append(p)
    return [s.strip() for s in out if s.strip()]


_kokoro = None


def tts(text, speed=None):
    global _kokoro
    speed = speed or SPEED
    key = hashlib.md5(f"{VOICE}|{speed}|{text}".encode()).hexdigest()
    p = f"{ROOT}/cache/tts/{key}.wav"
    if os.path.exists(p):
        a, _ = sf.read(p, dtype="float32")
        return a
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    spoken = speakable(text)
    lang = "en-gb" if VOICE[:1] == "b" else "en-us"
    a, sr = _kokoro.create(spoken, voice=VOICE, speed=speed, lang=lang)
    a = a.astype(np.float32)
    # trim leading/trailing silence
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - 240): nz[-1] + 1200]
    os.makedirs(os.path.dirname(p), exist_ok=True)
    sf.write(p, a, SR)
    return a


def speakable(t):
    t = t.replace("—", ", ").replace("–", " to ").replace("&", " and ")
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    t = re.sub(r"\b(\d+)\s?°C\b", r"\1 degrees Celsius", t)
    t = re.sub(r"\b(\d+)\s?°F\b", r"\1 degrees Fahrenheit", t)
    t = re.sub(r"-(\d+) degrees", r"minus \1 degrees", t)
    t = re.sub(r"\$(\d+(?:\.\d+)?) million", r"\1 million dollars", t)
    t = re.sub(r"\$(\d+(?:,\d{3})*)", lambda m: m.group(1).replace(",", "") + " dollars", t)
    t = re.sub(r"\bkm\b", "kilometres", t)
    t = t.replace("D.B.", "D. B.")
    return t


def build_audio(scenes):
    """Synthesize narration; return audio and per-scene / per-sentence timings."""
    chunks, t = [], 0.0
    timings = []
    for si, sc in enumerate(scenes):
        big = sc["type"] in ("title", "chapter")
        if big and si > 0:
            chunks.append(np.zeros(int(GAP_SCENE_BIG * SR), np.float32)); t += GAP_SCENE_BIG
        sc_start = t
        sc["sents"] = []
        for pi, par in enumerate(sc["paras"]):
            ss = sentences(par)
            for k, s in enumerate(ss):
                short = len(s.split()) <= SHORT_WORDS
                a = tts(s, SPEED * SHORT_SLOW if short else None)
                sc["sents"].append((t, t + len(a) / SR, s))
                chunks.append(a); t += len(a) / SR
                g = pause_after(s, k == len(ss) - 1)
                chunks.append(np.zeros(int(g * SR), np.float32)); t += g
            extra = max(0.0, GAP_PARA - g)
            chunks.append(np.zeros(int(extra * SR), np.float32)); t += extra
        if not sc["paras"]:
            hold = 4.0 if big else 3.0
            chunks.append(np.zeros(int(hold * SR), np.float32)); t += hold
        sc["start"], sc["end"] = sc_start, t
    chunks.append(np.zeros(int(3 * SR), np.float32)); t += 3
    scenes[-1]["end"] = t
    # make scene boundaries contiguous
    for i in range(1, len(scenes)):
        scenes[i]["start"] = scenes[i - 1]["end"]
    return np.concatenate(chunks), t


def ambient(dur, seed=0):
    n = int(dur * SR)
    tt = np.arange(n, dtype=np.float32) / SR
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * tt / 23.0)
    pad = (np.sin(2 * np.pi * 55 * tt) * 0.5 + np.sin(2 * np.pi * 82.4 * tt) * 0.3 +
           np.sin(2 * np.pi * 110.3 * tt + np.sin(2 * np.pi * 0.05 * tt)) * 0.2) * lfo
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 1, n).astype(np.float32)
    # cheap low-pass (one-pole) for wind
    k = 0.015
    out = np.empty_like(noise); acc = 0.0
    # vectorized-ish via cumulative filter in blocks
    from scipy.signal import lfilter
    wind = lfilter([k], [1, -(1 - k)], noise).astype(np.float32)
    wind *= 0.5 + 0.5 * np.sin(2 * np.pi * tt / 37.0 + 1.3)
    a = pad * 0.035 + wind * 0.25
    fade = np.minimum(1, np.minimum(tt / 4, (dur - tt) / 4))
    return (a * fade).astype(np.float32)


def render_still(sc, i, ep):
    t, a = sc["type"], sc["arg"]
    seed = i * 13 + 5
    parts = [p.strip() for p in a.split("|")]
    if t == "title":
        return V.scene_title(ep["title"], ep.get("subtitle", ""), seed)
    if t == "chapter":
        ep["_ch"] = ep.get("_ch", 0) + 1
        return V.scene_chapter(ep["_ch"], a, seed)
    if t == "map":
        lat, lon, span = [float(x) for x in parts[0].split(",")]
        extra = []
        if len(parts) > 2:
            for e in parts[2].split(";"):
                b = [x.strip() for x in e.split(",")]
                if len(b) >= 3:
                    extra.append((float(b[0]), float(b[1]), ",".join(b[2:])))
        return V.scene_map(lat, lon, span, parts[1], seed, extra)
    if t == "fact":
        return V.scene_fact(parts[0], parts[1] if len(parts) > 1 else "", seed)
    if t == "doc":
        lines = [x.strip() for x in parts[1].split(";")] if len(parts) > 1 else []
        return V.scene_doc(parts[0], lines, seed, parts[2] if len(parts) > 2 else None)
    if t == "quote":
        return V.scene_quote(parts[0], parts[1] if len(parts) > 1 else "", seed)
    if t == "timeline":
        items = []
        for e in a.split(";"):
            d, _, x = e.partition(" - ")
            items.append((d.strip(), x.strip()))
        return V.scene_timeline(items, seed)
    if t == "list":
        items = [x.strip() for x in parts[1].split(";")]
        hl = int(parts[2]) if len(parts) > 2 and parts[2] else None
        return V.scene_list(parts[0], items, hl, seed)
    if t == "image":
        return V.scene_image(parts[0], parts[1] if len(parts) > 1 else "",
                             parts[2] if len(parts) > 2 else "", seed)
    return V.scene_atmos(a, seed)


def pic_credits(slug, scenes):
    """Credit lines for real pictures: [image] tags (3rd field) plus art/<slug>.credit.txt."""
    seen = []
    for sc in scenes:
        if sc["type"] == "image":
            parts = [p.strip() for p in sc["arg"].split("|")]
            if len(parts) > 2 and parts[2] and parts[2] not in seen:
                seen.append(parts[2])
    cf = f"{ROOT}/art/{slug}.credit.txt"
    if os.path.exists(cf):
        for ln in open(cf, encoding="utf-8").read().splitlines():
            if ln.strip() and ln.strip() not in seen:
                seen.append(ln.strip())
    return (["Pictures:"] + [f"- {c}" for c in seen] + [""]) if seen else []


def ass_time(x):
    x = max(0, x)
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f"{h}:{m:02d}:{s:05.2f}"


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,44,&H00F0F2F4,&H000000FF,&H78000000,&H78000000,0,0,0,0,100,100,0,0,3,10,0,2,260,260,64,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def caption_chunks(start, end, text, maxw=11):
    words = text.split()
    n = max(1, math.ceil(len(words) / maxw))
    per = math.ceil(len(words) / n)
    groups = [words[i:i + per] for i in range(0, len(words), per)]
    total = sum(len(" ".join(g)) for g in groups)
    out, t = [], start
    for g in groups:
        s = " ".join(g)
        d = (end - start) * len(s) / total
        out.append((t, t + d, s)); t += d
    return out


def srt_time(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = int(x % 60); ms = int(round((x - int(x)) * 1000))
    if ms == 1000:
        s += 1; ms = 0
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); raise SystemExit(1)


def main(path, stage="all"):
    slug = os.path.splitext(os.path.basename(path))[0]
    out = f"{ROOT}/out/{slug}"
    os.makedirs(f"{out}/scenes", exist_ok=True)
    meta, scenes = parse(path)
    global SPEED, VOICE
    if meta.get("speed"):
        SPEED = float(meta["speed"])
    VOICE = voice_for(meta, slug)
    print(f"{slug}: voice {VOICE}", flush=True)
    audio, dur = build_audio(scenes)
    print(f"{slug}: narration {dur/60:.1f} min, {len(scenes)} scenes, "
          f"{sum(len(p.split()) for s in scenes for p in s['paras'])} words", flush=True)
    if stage == "tts":
        return
    amb = ambient(dur, seed=len(slug))
    if len(amb) != len(audio):   # float rounding in dur*SR can differ by a few samples
        amb = np.pad(amb, (0, max(0, len(audio) - len(amb))))[:len(audio)]
    mix = audio + amb
    peak = np.max(np.abs(mix)); mix = mix / max(peak, 1e-6) * 0.89
    sf.write(f"{out}/audio.wav", mix, SR)

    # subtitles (SRT for upload) + per-scene ASS (burned in)
    srt, k = [], 1
    for sc in scenes:
        for (a, b, s) in sc["sents"]:
            for (x, y, c) in caption_chunks(a, b, s):
                srt.append(f"{k}\n{srt_time(x)} --> {srt_time(y)}\n{c}\n"); k += 1
    open(f"{out}/captions.srt", "w").write("\n".join(srt))

    # render & encode scenes (frame-accurate boundaries)
    ep = dict(meta)
    concat = []
    for i, sc in enumerate(scenes):
        f0, f1 = round(sc["start"] * FPS), round(sc["end"] * FPS)
        nfr = max(1, f1 - f0); d = nfr / FPS
        still = f"{out}/scenes/{i:03d}.jpg"
        clip = f"{out}/scenes/{i:03d}.mp4"
        if not os.path.exists(clip):
            render_still(sc, i, ep).save(still, quality=92)
            assf = f"{out}/scenes/{i:03d}.ass"
            lines = [ASS_HEAD]
            for (a, b, s) in sc["sents"]:
                for (x, y, c) in caption_chunks(a, b, s):
                    lines.append(f"Dialogue: 0,{ass_time(x - f0 / FPS)},{ass_time(y - f0 / FPS)},Cap,,0,0,0,,{c}")
            open(assf, "w").write("\n".join(lines))
            dx, dy = (V.BIG[0] - V.W), (V.BIG[1] - V.H)
            dirs = [(0, 0, 1, 1), (1, 0, -1, 1), (0, 1, 1, -1), (1, 1, -1, -1)][i % 4]
            xe = f"{dx}*({dirs[0]}+{dirs[2]}*t/{d:.3f})"
            ye = f"{dy}*({dirs[1]}+{dirs[3]}*t/{d:.3f})"
            vf = f"crop={V.W}:{V.H}:x='{xe}':y='{ye}',format=yuv420p"
            if sc["type"] in ("title", "chapter"):
                vf += ",fade=t=in:st=0:d=0.8"
            vf += f",ass={assf}:fontsdir={ROOT}/fonts"
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", still,
                 "-frames:v", str(nfr), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "27",
                 "-tune", "stillimage", "-r", str(FPS), clip])
        concat.append(f"file '{clip}'")
        if i % 10 == 0:
            print(f"  scene {i}/{len(scenes)}", flush=True)
    open(f"{out}/concat.txt", "w").write("\n".join(concat))
    final = f"{out}/{slug}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/concat.txt",
         "-i", f"{out}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "96k", "-ac", "1",
         "-shortest", "-movflags", "+faststart", final])

    # thumbnail + description
    from thumbs import thumbnail
    th = [x.strip() for x in meta.get("thumb", meta["title"]).split("|")]
    art = f"{ROOT}/art/{slug}.jpg"
    glow = [float(x) for x in meta["thumbglow"].split(",")] if meta.get("thumbglow") else None
    thumbnail(th[0], th[1] if len(th) > 1 else "", seed=len(slug),
              art=art if os.path.exists(art) else None,
              clue=meta.get("thumbclue") or None, glow=glow).save(f"{out}/thumbnail.jpg", quality=92)
    chap = ["0:00 Intro"]
    n = 0
    for sc in scenes:
        if sc["type"] == "chapter":
            n += 1
            s = int(sc["start"]); chap.append(f"{s//60}:{s%60:02d} {sc['arg']}")
    desc = [meta.get("hook", meta.get("subtitle", "")), "", "Chapters:"] + chap + [
        "", "Sources and further reading:"] + [f"- {s}" for s in meta["sources"]] + [
        "", "Narration and visuals produced by The Lantern Files. Facts are checked against the sources above; "
        "where the evidence is disputed, we say so.", ""] + pic_credits(slug, scenes) + [
        " ".join("#" + re.sub(r"\W", "", t.title()) for t in meta.get("tags", "").split(",")[:4] if t.strip())]
    # YouTube rejects descriptions over 5,000 bytes: shorten long source notes, then drop sources from the end
    srcs = [f"- {s}" for s in meta["sources"]]
    i0 = desc.index("Sources and further reading:") + 1
    def fit(d): return len("\n".join(d).encode("utf-8")) <= 4900
    if not fit(desc):
        srcs = [re.sub(r"\s+([.;,])", r"\1", re.sub(r"\s*\(([^()]*)\)",
                lambda m: m.group(0) if len(m.group(1)) <= 14 else "", s)).replace("al..", "al.") for s in srcs]
        desc[i0:i0 + len(meta["sources"])] = srcs
    while not fit(desc) and len(srcs) > 3:
        desc.pop(i0 + len(srcs) - 1); srcs.pop()
    open(f"{out}/description.txt", "w").write("\n".join(desc))
    json.dump({"title": meta["title"], "tags": [t.strip() for t in meta.get("tags", "").split(",") if t.strip()],
               "duration_min": round(dur / 60, 1)}, open(f"{out}/meta.json", "w"), indent=1)
    print("done", final, f"{dur/60:.1f} min")


if __name__ == "__main__":
    st = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else "all"
    main(sys.argv[1], st)
