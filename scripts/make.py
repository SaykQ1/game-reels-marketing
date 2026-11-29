"""Voice and cut vertical reels (1080x1920, 30 fps) from gameplay frames recorded in the game engine.

Run it from the reels folder (or set REELS_DIR). project.json there: {"font", "logo", "sfx_dir", "fallback_music",
"voice", "rate", "pitch", "palette": {"outline", "text", "accent", "accent2"},
"transition": {"type": "dissolve|cut|dip|push|zoom", "duration": s, "colour": [r, g, b]}} (paths relative to the folder or absolute).

Each reel is one config, days/day_NN.json, cut from its own shots: raw/<shot>/f_#####.jpg, recorded in the editor
from shots.json by TrailerDirector (a "ui" shot also has f_#####_ui.png, the HUD, laid over it). Music is
music/track_NN.wav (one per day, music/compose_reels.py). Output: renders/day_NN.mp4.
House style (the user's rules): shots arrive with their line, 3-4.5 s each; the cut style follows the game's
genre and mood ("transition"); a flash or a shake only where a config asks for one ("flash"/"shake": [anchors]), every reel its own music, English only.

  python make.py            # every day that has a config
  python make.py 1 5 12     # just these days
  python make.py generic_reels   # a named reel: days/generic_reels.json

Config:
  hook   on-screen hook over the first line ("\\n" breaks it)    lines  VO lines, *word* = emphasis; the last one is
  cta    end-card text                                          spoken over the end card (the CTA)
  shots  [[anchor, clip, src_s, zoom_from, zoom_to, speed?], ...] clip may be "end", "wipe:<before>:<after>",
         "split:<top>:<bottom>"
  labels [[from, to, "TEXT", "yellow|cream|green", size?, y?], ...]  extra on-screen text (muted viewers)
  ui_keep {clip: [[x0,y0,x1,y1], scale]}  the one part of a ui shot's HUD to show (names stay out)
  hook_until  seconds the hook stays up (default: until line 1)
  gap / gaps  silence after a line (default 0.9 s) / per line, e.g. a longer one before a wordless shot
  line_at [s, s, …] earliest start of each line (rarely needed: prefer gaps and anchoring shots on lines)
  timer  [from, to]  a running stopwatch                       sfx  [[anchor, "pickup/pickup.wav", volume], ...]
  music  file in music/ (default track_NN.wav)                 end_bg  clip behind the end card
  flash / shake  [anchors] where a white flash (+ whoosh) or a shake is wanted (default: none)
Anchors: seconds (2.5), "L2" line 2's start, "E2.1" its 2nd emphasised word, "W2.3" its 4th word, "END" the
end; each may carry an offset: "L2+0.4".
"""
import asyncio, hashlib, json, math, os, random, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import edge_tts

# The reels folder (days/, raw/, music/, vo/, renders/, project.json) is the current directory, or REELS_DIR.
ROOT = Path(os.environ.get("REELS_DIR", Path.cwd())).resolve()
PROJECT = json.loads((ROOT / "project.json").read_text(encoding="utf-8")) if (ROOT / "project.json").exists() else {}


def _p(key, default=""):
    v = PROJECT.get(key, default)
    return Path(v) if v and Path(v).is_absolute() else (ROOT / v if v else None)


RAW = ROOT / "raw"                                  # raw/<shot>/f_#####.jpg (+ optional f_#####_ui.png), from the engine recorder
SFX = _p("sfx_dir") or ROOT / "sfx"                 # the game's own sound effects (sfx entries are paths inside it)
MUSIC = _p("fallback_music") or ROOT / "music" / "fallback.wav"
FONT = str(_p("font") or ROOT / "font.ttf")         # the game's display font (captions, hook, CTA)
LOGO = _p("logo") or ROOT / "logo.png"              # the game's logo, transparent PNG (end card)
W, H, FPS = 1080, 1920, 30
VOICE, RATE, PITCH = PROJECT.get("voice", "en-US-AvaMultilingualNeural"), PROJECT.get("rate", "+0%"), PROJECT.get("pitch", "+2Hz")   # calm: the normal rate
_pal = PROJECT.get("palette", {})   # outline, text, accent, accent2 as [r, g, b]: match the game's logo
BROWN, CREAM, YELLOW, GREEN = (tuple(_pal.get("outline", (74, 40, 22))), tuple(_pal.get("text", (255, 244, 222))),
                               tuple(_pal.get("accent", (255, 206, 60))), tuple(_pal.get("accent2", (120, 190, 70))))
COLOURS = {"yellow": YELLOW, "cream": CREAM, "green": GREEN}
MAX_LEN = 30.0
# How an ordinary cut looks: pick it for the game's genre and mood (project.json "transition", or per reel in its config):
#   dissolve  soft cross-fade            cozy, wholesome, relaxing, story games
#   cut       hard cut                   action, shooters, sports, fast arcade, comedy timing
#   dip       fade through a colour      horror/thriller (black), dreamy or magical (white); "colour": [r, g, b]
#   push      the new shot slides in     playful, puzzle, platformers, upbeat casual
#   zoom      a quick punch-in           energetic, rhythm, roguelites, hype moments
TRANSITION = dict(type="dissolve", duration=0.5, colour=(0, 0, 0))
TRANSITION.update(PROJECT.get("transition", {}))


# ---------------------------------------------------------------- voice (cached by text)
async def _voice(text, mp3):
    com = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in com.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append({"w": ch["text"], "t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7})
    mp3.write_bytes(audio)
    mp3.with_suffix(".json").write_text(json.dumps(words), encoding="utf-8")


def voice(line):
    text = line.replace("*", "")
    mp3 = ROOT / "vo" / (hashlib.sha1(f"{VOICE}{RATE}{PITCH}{text}".encode()).hexdigest()[:16] + ".mp3")
    if not mp3.exists():
        mp3.parent.mkdir(exist_ok=True)
        asyncio.run(_voice(text, mp3))
    return mp3, json.loads(mp3.with_suffix(".json").read_text(encoding="utf-8"))


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


# ---------------------------------------------------------------- drawing helpers
_fonts, _nframes = {}, {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def text_img(parts, size, stroke=None):
    """parts: [(text, colour)] on one line, the logo's brown outline and a soft shadow."""
    f = font(size)
    stroke = stroke or max(6, size // 9)
    space = f.getlength(" ")
    widths = [f.getlength(s) for s, _ in parts]
    tw = int(sum(widths) + space * (len(parts) - 1)) + stroke * 2 + 40
    th = int(size * 1.45) + stroke * 2 + 40
    img = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    x = stroke + 20
    for (s, col), w in zip(parts, widths):
        ImageDraw.Draw(sh).text((x + 5, 28), s, font=f, fill=(30, 15, 5, 170), stroke_width=stroke, stroke_fill=(30, 15, 5, 170))
        x += w + space
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    x = stroke + 20
    for (s, col), w in zip(parts, widths):
        d.text((x, 20), s, font=f, fill=col, stroke_width=stroke, stroke_fill=BROWN)
        x += w + space
    return fit(img)


def fit(img, maxw=W - 200):   # room for the pop-in overshoot (x1.25) inside the frame
    return img if img.width <= maxw else img.resize((maxw, int(img.height * maxw / img.width)), Image.BICUBIC)


def block(text, size, colour):
    """Several lines ("\\n") stacked into one image."""
    rows = [text_img([(r, colour)], size) for r in text.split("\n")]
    out = Image.new("RGBA", (max(r.width for r in rows), sum(r.height for r in rows) - 40 * (len(rows) - 1)), (0, 0, 0, 0))
    y = 0
    for r in rows:
        out.alpha_composite(r, ((out.width - r.width) // 2, y))
        y += r.height - 40
    return out


def paste_center(frame, img, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BICUBIC)
    if rot:
        img = img.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def pop(age, d=0.18):
    if age < 0:
        return 0
    x = min(age / d, 1)
    return 1 + 0.25 * math.sin(x * math.pi) * (1 - x * 0.3) if x < 1 else 1.0


def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def nframes(name):
    if name not in _nframes:
        _nframes[name] = len(list((RAW / name).glob("f_?????.jpg")))
        assert _nframes[name], "no frames for " + name
    return _nframes[name]


UI_KEEP = {}   # clip -> ([x0, y0, x1, y1], scale): the only part of its HUD that goes in the reel


def clip_frame(name, k):
    """
    Frame k of a recorded shot. A "ui" shot's HUD layer (f_#####_ui.png) is laid over it, but only the part a config
    keeps ("ui_keep": {clip: [[x0, y0, x1, y1], scale]}), enlarged so it reads on a phone. The rest of the HUD stays out:
    it carries the players' names (never in a public reel), the clock and the coins.
    """
    k = min(max(int(k), 0), nframes(name) - 1)
    img = Image.open(RAW / name / f"f_{k:05d}.jpg").convert("RGB")
    ui = RAW / name / f"f_{k:05d}_ui.png"
    if ui.exists() and name in UI_KEEP:
        (x0, y0, x1, y1), sc = UI_KEEP[name]
        part = Image.open(ui).convert("RGBA").crop((x0, y0, x1, y1))
        part = part.resize((int(part.width * sc), int(part.height * sc)), Image.LANCZOS)
        img = img.convert("RGBA")
        img.alpha_composite(part, (int((x0 + x1) / 2 - part.width / 2), int((y0 + y1) / 2 - part.height / 2)))
        img = img.convert("RGB")
    return img


def view(img, z, shake=(0, 0)):
    if z <= 1.0001 and shake == (0, 0):
        return img
    w, h = W / z, H / z
    cx = min(max(W / 2 + shake[0], w / 2), W - w / 2)
    cy = min(max(H / 2 + shake[1], h / 2), H - h / 2)
    return img.resize((W, H), Image.BICUBIC, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))


def align(words, toks, length):
    """The voice's word timings, one per script token: a boundary the voice spoke as several words ("Three gardens")
    is split evenly over its duration; if they still don't line up, the tokens are spread evenly over the line."""
    out = []
    for w in words:
        parts = w["w"].split()
        for n, p in enumerate(parts):
            d = w["d"] / len(parts)
            out.append({"w": p, "t": w["t"] + n * d, "d": d})
    if len(out) == len(toks):
        return out
    print(f"  timing fallback: {toks} vs {[w['w'] for w in words]}")
    d = (length - 0.1) / len(toks)
    return [{"w": tk, "t": 0.05 + n * d, "d": d} for n, tk in enumerate(toks)]


# ---------------------------------------------------------------- one reel
def make(day):
    """day: a number (days/day_NN.json -> renders/day_NN.mp4) or a name (days/<name>.json -> renders/<name>.mp4)."""
    name = f"day_{day:02d}" if isinstance(day, int) else day
    cfg = json.loads((ROOT / "days" / f"{name}.json").read_text(encoding="utf-8"))
    random.seed(sum(map(ord, name)))
    UI_KEEP.clear()
    UI_KEEP.update({c: (v[0], v[1]) for c, v in cfg.get("ui_keep", {}).items()})

    # timeline from the voice
    L, t = [], 0.2
    line_at = cfg.get("line_at", [])   # optional: a line starts no earlier than this (seconds), so the voice waits for its shot
    for i, text in enumerate(cfg["lines"]):
        if i < len(line_at) and line_at[i] is not None:
            t = max(t, float(line_at[i]))
        mp3, words = voice(text)
        toks = text.split()
        words = align(words, toks, dur(mp3))
        inside = False   # *several words* emphasise every word between the stars
        for w, tok in zip(words, toks):
            w["t"] += t
            w["emph"] = inside or "*" in tok
            if tok.count("*") % 2:
                inside = not inside
            w["shown"] = tok.replace("*", "")
        d = dur(mp3)
        L.append({"start": t, "end": t + d, "words": words, "mp3": mp3})
        gaps = cfg.get("gaps", [])   # silence after each line (default "gap"): ~1 s, then the next shot and line
        t += d + ((gaps[i] if i < len(gaps) and gaps[i] is not None else cfg.get("gap", 0.9)) if i < len(cfg["lines"]) - 1 else 0)
    LENGTH = t + cfg.get("tail", 1.6)
    L[-1]["end"] = LENGTH
    for i in range(len(L) - 1):
        L[i]["end"] = L[i + 1]["start"]

    def at(a):
        if isinstance(a, (int, float)):
            return float(a)
        m = re.fullmatch(r"(?:([LEW])(\d+)(?:\.(\d+))?|(END))([+-][\d.]+)?", a)
        assert m, (day, a)
        kind, i, k, end, off = m.groups()
        if end:
            v = LENGTH
        elif kind == "L":
            v = L[int(i)]["start"]
        elif kind == "E":
            v = [w["t"] for w in L[int(i)]["words"] if w["emph"]][int(k or 0)]
        else:
            v = L[int(i)]["words"][int(k or 0)]["t"]
        return v + float(off or 0)

    shots = sorted([(at(s[0]), s[1], s[2], s[3], s[4], s[5] if len(s) > 5 else 1.0) for s in cfg["shots"]], key=lambda s: s[0])
    shots[0] = (0.0,) + shots[0][1:]
    # cuts dissolve softly; a flash (white pop + whoosh) and a shake are only where a config asks for them
    flashes = [at(a) for a in cfg.get("flash", [])]
    punches = [at(a) for a in cfg.get("shake", [])]
    labels = [(at(a), at(b), block(txt, 88 if len(rest) < 2 else rest[1], COLOURS.get(rest[0] if rest else "cream")),
               rest[2] if len(rest) > 2 else 330) for a, b, txt, *rest in cfg.get("labels", [])]
    timer = [at(x) for x in cfg["timer"]] if cfg.get("timer") else None

    # a held last frame is fine for a beat; warn if a clip runs out long before its shot ends
    for i, (s0, clip, src, za, zb, sp) in enumerate(shots):
        s1 = shots[i + 1][0] if i + 1 < len(shots) else LENGTH
        for c in clip.split(":")[1:] if ":" in clip else ([] if clip == "end" else [clip]):
            over = (src + (s1 - s0) * sp) - nframes(c) / FPS
            if over > 0.4:
                print(f"  day {day}: {c} runs out {over:.1f}s early (shot at {s0:.1f}s)")

    groups = []
    for ln in L:
        g = []
        for w in ln["words"]:
            g.append(w)
            if len(g) == 3 or w["shown"][-1] in ".,!?…" or len(w["shown"]) > 12:
                groups.append(g)
                g = []
        if g:
            groups.append(g)
    for i, g in enumerate(groups):
        g_end = groups[i + 1][0]["t"] if i + 1 < len(groups) else LENGTH - 0.6
        g.append(min(g_end, g[-1]["t"] + g[-1]["d"] + 0.5))

    cap_cache = {}

    def caption(g, upto):
        key = (id(g), upto)
        if key not in cap_cache:
            cap_cache[key] = text_img([(w["shown"].upper(), YELLOW if w["emph"] else CREAM) for w in g[:-1][:upto]], 100)
        return cap_cache[key]

    hook_img = block(cfg["hook"], 112, YELLOW)
    cta_img = block(cfg["cta"], 84, YELLOW)
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((900, int(900 * logo.height / logo.width)), Image.LANCZOS)
    end_clip = cfg.get("end_bg", "kitchen_orbit")
    end_at = [s[0] for s in shots if s[1] == "end"]
    end_at = end_at[0] if end_at else L[-1]["start"]
    cta_emph = [w["t"] for w in L[-1]["words"] if w["emph"]] or [L[-1]["start"]]

    def end_bg(k):
        small = clip_frame(end_clip, k).resize((270, 480), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
        return Image.blend(small.resize((W, H), Image.BICUBIC), Image.new("RGB", (W, H), (60, 35, 20)), 0.3)

    def base(i, t):
        """Shot i at time t, without any overlay. A shot keeps playing past its end so a dissolve can use it."""
        s0, clip, src, za, zb, sp = shots[i]
        s1 = shots[i + 1][0] if i + 1 < len(shots) else LENGTH
        p = ease((t - s0) / max(1e-3, s1 - s0))
        k = (src + (t - s0) * sp) * FPS
        since_punch = min([t - c for c in punches if c <= t], default=9)
        sh = 14 * (1 - since_punch / 0.25) if since_punch < 0.25 else 0
        shake = (random.uniform(-sh, sh), random.uniform(-sh, sh))
        z = (za + (zb - za) * min(p, 1)) * (1 + 0.04 * max(0, 1 - since_punch / 0.2))

        if clip == "end":
            fr = end_bg((t - s0) * FPS * 0.5).convert("RGBA")
            age = t - s0
            paste_center(fr, logo, W / 2, 640, pop(age, 0.3) * (1 + 0.02 * math.sin(age * 3)))
            if t >= cta_emph[0] - 0.3:
                paste_center(fr, cta_img, W / 2, 1060, pop(t - cta_emph[0] + 0.3), rot=-3)
        elif clip.startswith("wipe:"):
            _, a, b = clip.split(":")
            before, after = view(clip_frame(a, k), z, shake), view(clip_frame(b, k), z, shake)
            wp = ease((t - s0 - (s1 - s0) * 0.6) / 0.35)
            if wp <= 0:
                fr = before
            elif wp >= 1:
                fr = after
            else:
                x = int(W * wp * 1.3) - 150
                mask = Image.new("L", (W, H), 0)
                ImageDraw.Draw(mask).polygon([(0, 0), (x + 150, 0), (x - 150, H), (0, H)], fill=255)
                fr = Image.composite(after, before, mask)
            fr = fr.convert("RGBA")
        elif clip.startswith("split:"):
            _, a, b = clip.split(":")
            fr = Image.new("RGB", (W, H))
            for n, c in enumerate((a, b)):
                half = view(clip_frame(c, k), z).crop((0, H // 4, W, H // 4 + H // 2))
                fr.paste(half, (0, n * H // 2))
            ImageDraw.Draw(fr).rectangle((0, H // 2 - 6, W, H // 2 + 6), fill=CREAM)
            fr = fr.convert("RGBA")
        else:
            fr = view(clip_frame(clip, k), z, shake).convert("RGBA")
        return fr

    TR = dict(TRANSITION, **cfg.get("transition", {}))   # a reel may override the project's style

    def transition(prev, new, u):
        """The ordinary cut between two shots, u going 0 -> 1 over the transition's duration."""
        kind = TR["type"]
        if kind == "cut" or u >= 1:
            return new
        if kind == "dip":
            col = Image.new(new.mode, new.size, tuple(TR.get("colour", (0, 0, 0))) + ((255,) if new.mode == "RGBA" else ()))
            return Image.blend(prev, col, ease(u * 2)) if u < 0.5 else Image.blend(col, new, ease(u * 2 - 1))
        if kind == "push":
            x = int(W * (1 - ease(u)))
            out = prev.copy()
            out.paste(prev.crop((W - x, 0, W, H)), (0, 0))
            out.paste(new.crop((0, 0, W - x, H)), (x, 0))
            return out
        if kind == "zoom":
            z = 1 + 0.35 * (1 - ease(u))
            return Image.blend(prev, view(new.convert("RGB"), z).convert(new.mode), ease(min(1, u * 1.6)))
        return Image.blend(prev, new, ease(u))   # dissolve

    def frame_at(t):
        i = max(k for k, s in enumerate(shots) if s[0] <= t)
        clip = shots[i][1]
        fr = base(i, t)
        since = t - shots[i][0]
        if i > 0 and shots[i][0] not in flashes and since < TR["duration"]:
            fr = transition(base(i - 1, t), fr, since / TR["duration"])

        if t < cfg.get("hook_until", L[1]["start"]):
            paste_center(fr, hook_img, W / 2, 330, pop(t + 0.25, 0.25) * (1 + 0.03 * math.sin(t * 9)), rot=-3)
        for a, b, img, y in labels:
            if a <= t < b:
                paste_center(fr, img, W / 2, y, pop(t - a), rot=random.Random(int(a * 10)).choice((-4, -2, 2, 4)))
        if timer and t >= timer[0]:
            el = min(t, timer[1]) - timer[0]
            col = GREEN if t >= timer[1] else CREAM
            img = text_img([(f"⏱ {int(el // 60)}:{el % 60:05.2f}", col)], 92) if font(92).getmask("⏱").getbbox() \
                else text_img([(f"{int(el // 60)}:{el % 60:05.2f}", col)], 92)
            paste_center(fr, img, W / 2, 210, 1.25 * pop(t - timer[1]) if t >= timer[1] else 1.0)

        if clip != "end":
            for g in groups:
                if g[0]["t"] <= t < g[-1]:
                    upto = sum(1 for w in g[:-1] if w["t"] <= t)
                    newest = max(w["t"] for w in g[:-1] if w["t"] <= t)
                    paste_center(fr, caption(g, upto), W / 2, 1300, pop(t - newest, 0.14))

        since_flash = min([t - c for c in flashes if c <= t], default=9)
        if since_flash < 0.12:
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.4 * (1 - since_flash / 0.12))
        return fr.convert("RGB")

    out = ROOT / "renders"
    out.mkdir(exist_ok=True)
    video = out / f"{name}_video.mp4"
    n = int(LENGTH * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(video)],
                          stdin=subprocess.PIPE)
    for k in range(n):
        ff.stdin.write(frame_at(k / FPS).tobytes())
    ff.stdin.close()
    ff.wait()

    # audio: voice + this reel's own ducked music + whooshes on flashes + game sfx
    music = ROOT / "music" / cfg.get("music", f"track_{day:02d}.wav" if isinstance(day, int) else "")
    if not music.exists():
        print(f"  day {day}: no {music.name}, using the trailer theme")
        music = MUSIC
    inputs = ["-i", str(video), "-ss", str(cfg.get("music_from", 0.0 if music != MUSIC else 25.0)), "-i", str(music)]
    filt, vl = [], []
    for k, ln in enumerate(L):
        inputs += ["-i", str(ln["mp3"])]
        ms = int(ln["start"] * 1000)
        filt.append(f"[{k + 2}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}]")
        vl.append(f"[v{k}]")
    filt.append(f"{''.join(vl)}amix=inputs={len(L)}:normalize=0,volume=1.6,atrim=0:{LENGTH:.2f}[vo]")
    filt.append("[vo]asplit[vo1][vo2]")
    filt.append(f"[1:a]aresample=48000,volume={cfg.get('music_vol', 0.55)},afade=t=out:st={LENGTH - 1.5:.2f}:d=1.5,atrim=0:{LENGTH:.2f}[mus]")
    filt.append("[mus][vo2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]")
    fx = []
    for k, c in enumerate(flashes):
        ms = int(max(0, c - 0.12) * 1000)
        filt.append(f"anoisesrc=d=0.3:c=pink:a=0.5:r=48000,highpass=f=900,lowpass=f=6000,afade=t=in:d=0.12,afade=t=out:st=0.12:d=0.18,"
                    f"volume=0.3,adelay={ms}|{ms},apad[w{k}]")
        fx.append(f"[w{k}]")
    base = len(L) + 2
    for k, (a, sfx_file, vol) in enumerate(cfg.get("sfx", [])):
        inputs += ["-i", str(SFX / sfx_file)]
        ms = int(max(0, at(a)) * 1000)
        filt.append(f"[{base + k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms},apad[s{k}]")
        fx.append(f"[s{k}]")
    if not fx:
        filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{LENGTH:.2f}[fx0]")
        fx.append("[fx0]")
    filt.append(f"{''.join(fx)}amix=inputs={len(fx)}:normalize=0,atrim=0:{LENGTH:.2f}[fx]")
    filt.append("[vo1][duck][fx]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]")
    final = out / f"{name}.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
                           "-shortest", str(final)])
    video.unlink()
    print(f"{name}: {final.name} {LENGTH:.1f}s" + (f"  ** OVER {MAX_LEN:.0f}s **" if LENGTH > MAX_LEN else ""), flush=True)


if __name__ == "__main__":
    days = [int(a) if a.isdigit() else a for a in sys.argv[1:]] or sorted(int(p.stem[4:]) for p in (ROOT / "days").glob("day_*.json"))
    failed = []
    for d in days:
        try:
            make(d)
        except Exception as e:   # one broken config must not stop the rest
            print(f"{d}: FAILED {type(e).__name__}: {e}", flush=True)
            failed.append(d)
    if failed:
        sys.exit(f"failed: {failed}")
