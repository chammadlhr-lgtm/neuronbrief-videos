"""Make a vertical (1080x1920) teaser Reel from a finished Lantern Files episode.

Usage: python3 teaser.py <slug> [a|b]    e.g. python3 teaser.py 05-somerton-man b
(a = cold open, b = a strong moment from the middle; see load_hook for hooks.json)
Needs:  videos/<slug>.mp4, ready/<slug>/captions.srt, episodes/<slug>.txt
Writes: teasers/<slug>[-b].mp4 and .txt (the social caption)

The teaser is the episode's cold open (cut at the last full sentence between
45 and 80 s), shown as the 16:9 picture over a blurred copy of itself, with a
case header on top, big burned-in captions, and a 3.5 s end card pointing to
the full episode on YouTube.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_S, MAX_S, END_CARD = 45.0, 80.0, 3.5


def ts(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


def parse_srt(path):
    out = []
    for block in open(path, encoding="utf-8").read().strip().split("\n\n"):
        lines = block.strip().split("\n")
        if len(lines) < 3:
            continue
        a, b = lines[1].split(" --> ")
        f = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x.replace(",", ".")))(*s.strip().split(":"))
        out.append((f(a), f(b), " ".join(lines[2:]).strip()))
    return out


def header(slug):
    meta = {}
    for line in open(os.path.join(HERE, "episodes", slug + ".txt"), encoding="utf-8"):
        if line.strip() == "---":
            break
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta


def esc(s):
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


def load_hook(slug, variant):
    """teasers/hooks.json: {slug: {"a": {...}, "b": {...}}} (a bare 2-item list = a.cover).
    Keys: cover [line1, line2] (bold cover hook), punch [[sec, "PHRASE"], ...] (pop-up phrases,
    seconds from the clip start), caption (social caption), b only: start, end (episode seconds)."""
    path = os.path.join(HERE, "teasers", "hooks.json")
    h = json.load(open(path, encoding="utf-8")).get(slug, {}) if os.path.exists(path) else {}
    if isinstance(h, list):
        h = {"a": {"cover": h}}
    return h.get(variant, {})


def main(slug, variant="a"):
    meta = header(slug)
    hook = load_hook(slug, variant)
    caps = parse_srt(os.path.join(HERE, "ready", slug, "captions.srt"))
    if variant == "a":
        t0, lo, hi = 0.0, MIN_S, MAX_S
    else:  # a strong moment from the middle of the episode
        if "start" not in hook or "end" not in hook:
            sys.exit(f"hooks.json needs {slug}.b.start and .end (episode seconds)")
        t0 = max(c[0] for c in caps if c[0] <= hook["start"] + 0.01)
        lo, hi = t0 + 20, float(hook["end"]) + 0.01
    ends = [c[1] for c in caps if lo <= c[1] <= hi and re.search(r"[.?!]$", c[2])]
    stop = max(ends) if ends else min(hi, caps[-1][1])
    stop = round(stop + 0.35, 2)
    t0 = max(0.0, t0 - 0.15)
    cut = round(stop - t0, 2)
    total = cut + END_CARD

    lines, tag = meta["THUMB"].split("|")
    l1, l2 = [x.strip().upper() for x in lines.split("/")]
    tag = tag.strip().upper()
    if hook.get("cover"):
        l1, l2 = [x.strip().upper() for x in hook["cover"]]
    case = meta["TITLE"].split(":")[0].strip()

    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Tag,Oswald,56,&H00FFFFFF,&H00FFFFFF,&H001B1BC8,&H001B1BC8,-1,0,0,0,100,100,2,0,3,14,0,8,60,60,130,1
Style: Big,Oswald,128,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,8,5,8,40,40,0,1
Style: Big2,Oswald,128,&H00000000,&H00000000,&H0035C8FF,&H0035C8FF,-1,0,0,0,100,100,1,0,3,16,0,8,40,40,0,1
Style: Cap,Inter,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,0,0,1,6,3,8,70,70,1260,1
Style: Punch,Oswald,124,&H0035C8FF,&H0035C8FF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,1,10,6,5,40,40,0,1
Style: Brand,Special Elite,46,&H00D8E6F0,&H00D8E6F0,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,3,0,2,60,60,110,1
Style: End,Oswald,110,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,1,0,1,5,0,5,60,60,0,1
Style: EndS,Inter,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{ts(0)},{ts(cut)},Tag,,0,0,0,,{esc(tag)}
Dialogue: 2,{ts(0)},{ts(cut)},Big,,0,0,0,,{{\\pos(540,270)\\an8}}{esc(l1)}
Dialogue: 2,{ts(0)},{ts(cut)},Big2,,0,0,0,,{{\\pos(540,440)\\an8}}{esc(l2)}
Dialogue: 2,{ts(0)},{ts(total)},Brand,,0,0,0,,THE LANTERN FILES
"""
    for a, b, t in caps:
        if b <= t0:
            continue
        if a >= stop:
            break
        ass += f"Dialogue: 1,{ts(max(a, t0) - t0)},{ts(min(b, stop) - t0)},Cap,,0,0,0,,{esc(t)}\n"
    for at, phrase in hook.get("punch", []):
        at = float(at)
        if at < cut - 1:
            ass += (f"Dialogue: 4,{ts(at)},{ts(min(at + 2.6, cut))},Punch,,0,0,0,,"
                    f"{{\\pos(540,1590)\\fscx60\\fscy60\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)}}{esc(phrase.upper())}\n")
    ass += f"Dialogue: 3,{ts(cut)},{ts(total)},End,,0,0,0,,{{\\pos(540,800)}}{esc(case.upper())}\n"
    ass += f"Dialogue: 3,{ts(cut)},{ts(total)},EndS,,0,0,0,,{{\\pos(540,1000)}}Full documentary on YouTube\\N{{\\c&H0035C8FF&}}The Lantern Files\n"

    name = slug if variant == "a" else f"{slug}-{variant}"
    os.makedirs(os.path.join(HERE, "teasers"), exist_ok=True)
    ass_path = os.path.join(HERE, "teasers", name + ".ass")
    open(ass_path, "w", encoding="utf-8").write(ass)
    out = os.path.join(HERE, "teasers", name + ".mp4")
    src = os.path.join(HERE, "videos", slug + ".mp4")

    fc = (
        f"[0:v]trim={t0}:{stop},setpts=PTS-STARTPTS,split=2[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.22[bg];"
        "[b]scale=1080:-2[fg];"
        "[bg][fg]overlay=0:640[v1];"
        f"[v1]tpad=stop_mode=clone:stop_duration={END_CARD},"
        f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.94:t=fill:enable='gte(t,{cut})',"
        f"ass={ass_path}:fontsdir={os.path.join(HERE, 'fonts')},fps=30,format=yuv420p[v];"
        f"[0:a]atrim={t0}:{stop},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.15,afade=t=out:st={cut - 0.6}:d=0.6,"
        f"apad=pad_dur={END_CARD},aresample=44100[aud]"
    )
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter_complex", fc,
                    "-map", "[v]", "-map", "[aud]", "-t", f"{total}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-profile:v", "high",
                    "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-movflags", "+faststart", out], check=True)

    tags = [t.strip() for t in meta.get("TAGS", "").split(",") if t.strip()]
    hashtags = " ".join("#" + re.sub(r"[^A-Za-z0-9]", "", t.title()) for t in tags[:4])
    body = hook.get("caption") or (f"{meta.get('HOOK', '').split('. ')[0].rstrip('.')}.\n\n"
                                   f"{meta.get('SUBTITLE', '')}")
    caption = (f"{body}\n\n"
               f"Watch the full {case} documentary on YouTube: The Lantern Files (link in bio).\n\n"
               f"{hashtags} #TheLanternFiles #Mystery #TrueStory")
    open(os.path.join(HERE, "teasers", name + ".txt"), "w", encoding="utf-8").write(caption)
    os.remove(ass_path)
    print(out, f"{total:.1f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "a")
