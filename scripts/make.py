"""Voice and cut vertical reels (1080x1920, 30 fps) from gameplay frames recorded in the game engine.

Run it from the reels folder (or set REELS_DIR). project.json there: {"font", "logo", "sfx_dir", "fallback_music",
"raw_dir", "voice", "rate", "pitch", "palette": {"outline", "text", "accent", "accent2"},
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
  loop   true = a short loop (5-9 s): no end card, the hook stays up, and the last frames blend back into the first
         so the reel restarts without a seam. "lines" may be left out; give "length" (seconds) instead
  music  false = no music in the file (only the game's sfx): for a reel that gets a trending sound inside Instagram
  beats  [seconds, ...] or {"bpm": 120, "offset": 0.2} (from beats.py, for that trending sound): anchors "B0", "B4"
         then put cuts and punch-ins on its beats
  vo     false = a text-led reel: no voice, the lines appear as on-screen text at reading pace over the music
  end_style  "overlay" (default): the logo and CTA sit over live footage (end_bg, or the last shot carrying on);
         "card": the old blurred logo card. Keep the ending short either way: a static card is where viewers leave
  punch  [anchors]: a gentle push-in that holds to the end of the shot. Only on a real payoff, 2 per reel at most and
         3 s apart; never on every word (it makes people feel sick)
  captions  burned-in captions of the lines: off by default for a voiced reel (true turns them on), always on for a
         text-led one (its lines are the captions). The hook and labels show either way
  cover  true (or project.json "cover": true) also writes renders/<name>_cover.jpg (off by default);  cover_at  its frame
  caption_y  where the captions sit (default 1300);  hook_y  where the hook sits (default 380; lower it when the action is up there)
project.json may also set "vo", "captions", "end_style", "end_bg" and "grade": {"contrast", "saturation", "sharpen"}
(1.0 = untouched) for every reel. REELS_OUT = another output folder (default renders/).
Every render prints "lint" lines for the things that lose viewers (a long end card, a slow opening, text under
Instagram's UI). Fix them or know why not.
Anchors: seconds (2.5), "L2" line 2's start, "E2.1" its 2nd emphasised word, "W2.3" its 4th word, "END" the
end; each may carry an offset: "L2+0.4".
"""
import asyncio, hashlib, json, math, os, random, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
import edge_tts

# The reels folder (days/, raw/, music/, vo/, renders/, project.json) is the current directory, or REELS_DIR.
ROOT = Path(os.environ.get("REELS_DIR", Path.cwd())).resolve()
PROJECT = json.loads((ROOT / "project.json").read_text(encoding="utf-8")) if (ROOT / "project.json").exists() else {}


def _p(key, default=""):
    v = PROJECT.get(key, default)
    return Path(v) if v and Path(v).is_absolute() else (ROOT / v if v else None)


RAW = _p("raw_dir") or ROOT / "raw"                                  # raw/<shot>/f_#####.jpg (+ optional f_#####_ui.png), from the engine recorder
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
OUT = Path(os.environ.get("REELS_OUT", ROOT / "renders")).resolve()
SAFE_Y = (250, 1500)   # text outside this band sits under Instagram's own UI (top bar; username, caption and audio at the bottom)
GRADE = PROJECT.get("grade") or {}   # a light grade on the footage only (never the text): contrast, saturation, sharpen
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
    for key, enh in (("contrast", ImageEnhance.Contrast), ("saturation", ImageEnhance.Color), ("sharpen", ImageEnhance.Sharpness)):
        if GRADE.get(key, 1.0) != 1.0:
            img = enh(img).enhance(GRADE[key])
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
    opt = lambda key, default=None: cfg.get(key, PROJECT.get(key, default))   # a reel's own setting, else the project's
    VO, END = opt("vo", True), opt("end_style", "overlay")
    CAPS = opt("captions", not VO)   # off for a voiced reel unless asked for; a text-led reel is its captions
    random.seed(sum(map(ord, name)))
    UI_KEEP.clear()
    UI_KEEP.update({c: (v[0], v[1]) for c, v in cfg.get("ui_keep", {}).items()})

    # timeline from the voice
    L, t = [], 0.2
    line_at = cfg.get("line_at", [])   # optional: a line starts no earlier than this (seconds), so the voice waits for its shot
    lines = cfg.get("lines", [])
    for i, text in enumerate(lines):
        if i < len(line_at) and line_at[i] is not None:
            t = max(t, float(line_at[i]))
        toks = text.split()
        if VO:
            mp3, words = voice(text)
            d = dur(mp3)
            words = align(words, toks, d)
        else:   # text-led: the words land quickly, then the line is held long enough to read
            mp3, d = None, 0.7 + 0.33 * len(toks)
            words = [{"w": tk, "t": 0.16 * n, "d": 0.16} for n, tk in enumerate(toks)]
        inside = False   # *several words* emphasise every word between the stars
        for w, tok in zip(words, toks):
            w["t"] += t
            w["emph"] = inside or "*" in tok
            if tok.count("*") % 2:
                inside = not inside
            w["shown"] = tok.replace("*", "")
        L.append({"start": t, "end": t + d, "words": words, "mp3": mp3})
        gaps = cfg.get("gaps", [])   # silence after each line (default "gap"): ~1 s, then the next shot and line
        t += d + ((gaps[i] if i < len(gaps) and gaps[i] is not None else cfg.get("gap", 0.9)) if i < len(lines) - 1 else 0)
    LOOP = opt("loop", False)
    LENGTH = float(cfg["length"]) if "length" in cfg else t + cfg.get("tail", 0.4 if LOOP else 1.6 if END == "card" else 1.0)
    if L:
        L[-1]["end"] = LENGTH
    beats = cfg.get("beats", [])   # the beat grid of the sound the reel will get in the app
    if isinstance(beats, dict):
        beats = [beats.get("offset", 0.0) + n * 60.0 / beats["bpm"] for n in range(int(LENGTH * beats["bpm"] / 60) + 2)]
    for i in range(len(L) - 1):
        L[i]["end"] = L[i + 1]["start"]

    def at(a):
        if isinstance(a, (int, float)):
            return float(a)
        m = re.fullmatch(r"(?:([LEWB])(\d+)(?:\.(\d+))?|(END))([+-][\d.]+)?", a)
        assert m, (day, a)
        kind, i, k, end, off = m.groups()
        if end:
            v = LENGTH
        elif kind == "B":
            v = beats[int(i)]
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
    punch_in = cfg.get("punch") or []
    assert punch_in != "emph", "punch: name the 1-2 moments; a punch on every emphasised word makes people feel sick"
    punch_in = sorted(at(a) for a in punch_in)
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

    groups, rows = [], {}   # rows: a text-led line stays up whole, its groups stacked as rows (id(group) -> rows above the last, line end)
    for ln in L:
        g, first = [], len(groups)
        for w in ln["words"]:
            g.append(w)
            if len(g) == 3 or w["shown"][-1] in ".,!?…" or len(w["shown"]) > 12:
                groups.append(g)
                g = []
        if g:
            groups.append(g)
        for k, grp in enumerate(groups[first:]):
            rows[id(grp)] = (len(groups) - first - 1 - k, ln["end"] - 0.12)
    for i, g in enumerate(groups):
        g_end = groups[i + 1][0]["t"] if i + 1 < len(groups) else LENGTH - 0.6
        g.append(min(g_end, g[-1]["t"] + g[-1]["d"] + 0.5) if VO else rows[id(g)][1])

    cap_cache = {}
    CAP_Y = cfg.get("caption_y", 1300)

    def caption(g):
        """The group's words as separate images at fixed places, so the line doesn't re-centre as each word lands."""
        if id(g) not in cap_cache:
            f, words = font(100), [w["shown"].upper() for w in g[:-1]]
            widths, space = [f.getlength(s) for s in words], f.getlength(" ")
            total = sum(widths) + space * (len(words) - 1)
            sc = min(1.0, (W - 240) / total)
            x, out = W / 2 - total * sc / 2, []
            for s, wd, w in zip(words, widths, g[:-1]):
                out.append((text_img([(s, YELLOW if w["emph"] else CREAM)], 100), x + wd * sc / 2, sc, w["t"]))
                x += (wd + space) * sc
            cap_cache[id(g)] = out
        return cap_cache[id(g)]

    hook_img = block(cfg["hook"], 112, YELLOW)
    cta_img = block(cfg.get("cta") or " ", 84, YELLOW)
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((900, int(900 * logo.height / logo.width)), Image.LANCZOS)
    end_clip = opt("end_bg")
    scrim = Image.new("RGBA", (W, H), (20, 12, 6, 70))   # just enough for the logo to read over live footage
    end_at = [s[0] for s in shots if s[1] == "end"]
    end_at = end_at[0] if end_at else L[-1]["start"] if L and not LOOP else LENGTH
    cta_emph = ([w["t"] for w in L[-1]["words"] if w["emph"]] or [L[-1]["start"]]) if L else [end_at + 0.3]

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
        z *= 1 + 0.045 * sum(ease((t - c) / 0.45) for c in punch_in if s0 <= c <= t)   # a gentle push-in that holds until the cut

        if clip == "end":
            age = t - s0
            if END == "card" and end_clip:
                fr = end_bg(age * FPS * 0.5).convert("RGBA")
                paste_center(fr, logo, W / 2, 640, pop(age, 0.3) * (1 + 0.02 * math.sin(age * 3)))
                cta_y = 1060
            else:   # the game keeps moving behind the logo: end_bg live, or the shot before carrying on
                fr = (view(clip_frame(end_clip, (cfg.get("end_src", 0.0) + age) * FPS), 1 + 0.04 * ease(age / 3)).convert("RGBA")
                      if end_clip else base(i - 1, t) if i else Image.new("RGBA", (W, H), BROWN + (255,)))
                fr.alpha_composite(scrim)
                paste_center(fr, logo, W / 2, 600, 0.74 * pop(age, 0.3))
                cta_y = 930
            if t >= cta_emph[0] - 0.3:
                paste_center(fr, cta_img, W / 2, cta_y, pop(t - cta_emph[0] + 0.3), rot=-3)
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

    hook_until = cfg.get("hook_until", LENGTH + 1 if LOOP or not L else L[1]["start"] if len(L) > 1 else L[0]["end"])

    def frame_at(t, cover=False):
        i = max(k for k, s in enumerate(shots) if s[0] <= t)
        clip = shots[i][1]
        fr = base(i, t)
        since = t - shots[i][0]
        if i > 0 and shots[i][0] not in flashes and since < TR["duration"]:
            fr = transition(base(i - 1, t), fr, since / TR["duration"])

        if cover:   # the cover: this frame with the hook, nothing else (the grid crops it to the centre 3:4)
            paste_center(fr, hook_img, W / 2, cfg.get("hook_y", 420), rot=-3)
            return fr.convert("RGB")
        if t < hook_until:
            paste_center(fr, hook_img, W / 2, cfg.get("hook_y", 380), pop(t + 0.25, 0.25) * (1 + 0.03 * math.sin(t * 9)), rot=-3)
        for a, b, img, y in labels:
            if a <= t < b:
                paste_center(fr, img, W / 2, y, pop(t - a), rot=random.Random(int(a * 10)).choice((-4, -2, 2, 4)))
        if timer and t >= timer[0]:
            el = min(t, timer[1]) - timer[0]
            col = GREEN if t >= timer[1] else CREAM
            img = text_img([(f"⏱ {int(el // 60)}:{el % 60:05.2f}", col)], 92) if font(92).getmask("⏱").getbbox() \
                else text_img([(f"{int(el // 60)}:{el % 60:05.2f}", col)], 92)
            paste_center(fr, img, W / 2, 210, 1.25 * pop(t - timer[1]) if t >= timer[1] else 1.0)

        if clip != "end" and CAPS:
            for g in groups:
                if g[0]["t"] <= t < g[-1]:
                    for img, cx, sc, wt in caption(g):
                        if wt <= t:
                            paste_center(fr, img, cx, CAP_Y - (0 if VO else rows[id(g)][0] * 124), sc * (1 + 0.45 * (pop(t - wt, 0.14) - 1)))   # a small pop: the neighbours stay clear

        since_flash = min([t - c for c in flashes if c <= t], default=9)
        if since_flash < 0.12:
            fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.4 * (1 - since_flash / 0.12))
        return fr.convert("RGB")

    # lint: the things that make people scroll away, checked against this reel's own timeline
    cuts = [s[0] for s in shots if s[1] != "end" and s[0] < end_at]
    lint = []
    if END == "card" and (LENGTH - end_at) / LENGTH > 0.15:
        lint.append(f"the end card is {LENGTH - end_at:.1f}s of {LENGTH:.1f}s: viewers leave on a static card. Use end_style overlay or shorten it")
    if not [c for c in cuts[1:] + punch_in if c <= 3.0]:
        lint.append("nothing changes on screen in the first 3 s: open on the payoff, or cut sooner")
    if end_at / max(1, len(cuts)) > 3.6:
        lint.append(f"shots average {end_at / len(cuts):.1f}s: add a shot so something changes every 2-3 s")
    if len(punch_in) > 2 or any(b - a < 3.0 for a, b in zip(punch_in, punch_in[1:])):
        lint.append(f"{len(punch_in)} punch-ins: 2 at most, 3 s apart, only on a payoff. More zooming makes people feel sick")
    if len(cfg["hook"].split()) > 8:
        lint.append(f"the hook is {len(cfg['hook'].split())} words: 8 at most, readable in a second")
    game = str(PROJECT.get("game", "")).lower()
    if LOOP and LENGTH > 10:
        lint.append(f"a loop of {LENGTH:.1f}s: keep it to 5-9 s, one moment")
    if LOOP and any(s[1] == "end" for s in shots):
        lint.append("a loop has no end card: the logo breaks the loop. The name goes in the caption")
    if game and lines and game in lines[0].lower():
        lint.append("line 1 names the game: that reads as an ad. Open on the moment, name the game at the end")
    for a, b, img, y in labels:
        if not SAFE_Y[0] <= y <= SAFE_Y[1]:
            lint.append(f"a label at y={y} sits under Instagram's UI: keep text within y {SAFE_Y[0]}-{SAFE_Y[1]}")
    for msg in lint:
        print(f"  lint {name}: {msg}")

    out = OUT
    out.mkdir(parents=True, exist_ok=True)
    if opt("cover", False):
        frame_at(min(at(cfg.get("cover_at", 1.0)), LENGTH - 0.1), cover=True).save(out / f"{name}_cover.jpg", quality=93)
    video = out / f"{name}_video.mp4"
    n = int(LENGTH * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(video)],
                          stdin=subprocess.PIPE)
    first, fade = frame_at(0.0), 0.3   # a loop's last frames ease back into its first, so the restart has no seam
    for k in range(n):
        fr, left = frame_at(k / FPS), (n - 1 - k) / FPS
        if LOOP and left < fade:
            fr = Image.blend(fr, first, ease(1 - left / fade))
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    ff.wait()

    # audio: voice + this reel's own ducked music + whooshes on flashes + game sfx
    if cfg.get("music", True) is False:   # the sound comes from Instagram: the file carries only the game's sfx
        inputs = ["-i", str(video), "-f", "lavfi", "-t", f"{LENGTH:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
    else:
        music = ROOT / "music" / cfg.get("music", f"track_{day:02d}.wav" if isinstance(day, int) else "")
        if not music.is_file():
            print(f"  day {day}: no {music.name}, using the trailer theme")
            music = MUSIC
        inputs = ["-i", str(video), "-ss", str(cfg.get("music_from", 0.0 if music != MUSIC else 25.0)), "-i", str(music)]
    filt, vl = [], []
    voiced = [ln for ln in L if ln["mp3"]]
    for k, ln in enumerate(voiced):
        inputs += ["-i", str(ln["mp3"])]
        ms = int(ln["start"] * 1000)
        filt.append(f"[{k + 2}:a]aresample=48000,adelay={ms}|{ms},apad[v{k}]")
        vl.append(f"[v{k}]")
    filt.append(f"{''.join(vl)}amix=inputs={len(voiced)}:normalize=0,volume=1.6,atrim=0:{LENGTH:.2f}[vo]" if voiced
                else f"anullsrc=r=48000:cl=stereo,atrim=0:{LENGTH:.2f}[vo]")
    filt.append("[vo]asplit[vo1][vo2]")
    filt.append(f"[1:a]aresample=48000,volume={cfg.get('music_vol', 0.55 if voiced else 0.9)},afade=t=out:st={LENGTH - 1.5:.2f}:d=1.5,atrim=0:{LENGTH:.2f}[mus]")
    filt.append("[mus][vo2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[duck]")
    fx = []
    for k, c in enumerate(flashes):
        ms = int(max(0, c - 0.12) * 1000)
        filt.append(f"anoisesrc=d=0.3:c=pink:a=0.5:r=48000,highpass=f=900,lowpass=f=6000,afade=t=in:d=0.12,afade=t=out:st=0.12:d=0.18,"
                    f"volume=0.3,adelay={ms}|{ms},apad[w{k}]")
        fx.append(f"[w{k}]")
    first_sfx = len(voiced) + 2
    for k, (a, sfx_file, vol) in enumerate(cfg.get("sfx", [])):
        inputs += ["-i", str(SFX / sfx_file)]
        ms = int(max(0, at(a)) * 1000)
        filt.append(f"[{first_sfx + k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms},apad[s{k}]")
        fx.append(f"[s{k}]")
    if not fx:
        filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{LENGTH:.2f}[fx0]")
        fx.append("[fx0]")
    filt.append(f"{''.join(fx)}amix=inputs={len(fx)}:normalize=0,atrim=0:{LENGTH:.2f}[fx]")
    filt.append("[vo1][duck][fx]amix=inputs=3:normalize=0," + ("loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" if cfg.get("music", True) is not False
                                                              else "alimiter=limit=0.9") + "[a]")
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
