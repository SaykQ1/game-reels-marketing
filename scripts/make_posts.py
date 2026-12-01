"""Instagram feed posts (carousels and single images, 1080x1350) from the same in-engine frames the reels use.

Run it from the reels folder (or set REELS_DIR); it reads the same project.json as make.py (font, logo, palette,
raw_dir). Each post is one config, posts/<name>.json -> posts/out/<name>/01.jpg, 02.jpg, ... plus
posts/out/<name>_sheet.jpg, every slide side by side, to look at before anything is scheduled.

  python make_posts.py              # every post that has a config
  python make_posts.py post_01 faq  # just these

Config: {"slides": [slide, ...]}  (1 slide = a single-image post; Instagram takes up to 20)
A slide:
  image   "path.png" or [clip, seconds] (a frame of raw/<clip>/); none = a plain slide in the palette's colours
  images  [top, bottom] instead of image: a before/after or a two-role split, with "labels": ["BEFORE", "AFTER"]
  focus   [x, y] 0..1, the point of the frame the 4:5 crop keeps centred (default [0.5, 0.5]);  zoom  1.0 = fit
  title   the big line ("\\n" breaks it), accent colour       text  the body, wrapped for you
  kicker  a small line above the title ("DID YOU KNOW", "2 / 5")
  at      "top" (default), "center" or "bottom": where the text block sits
  swipe   true: a "SWIPE" arrow, bottom right (the first slide)   logo  true: the game's logo (the last slide)
The feed grid crops a 4:5 post to its centre 3:4, so text stays 90 px inside the edges; the script warns when a
slide carries more text than a thumb-scroller reads.
"""
import json, os, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(os.environ.get("REELS_DIR", Path.cwd())).resolve()
PROJECT = json.loads((ROOT / "project.json").read_text(encoding="utf-8")) if (ROOT / "project.json").exists() else {}


def _p(key, default):
    v = PROJECT.get(key)
    return (Path(v) if Path(v).is_absolute() else ROOT / v) if v else ROOT / default


RAW, FONT, LOGO = _p("raw_dir", "raw"), str(_p("font", "font.ttf")), _p("logo", "logo.png")
W, H = PROJECT.get("post_size", (1080, 1350))
MARGIN, FPS = 90, 30
_pal = PROJECT.get("palette", {})
OUTLINE, TEXT, ACCENT, ACCENT2 = (tuple(_pal.get(k, d)) for k, d in (("outline", (74, 40, 22)), ("text", (255, 244, 222)),
                                                                     ("accent", (255, 206, 60)), ("accent2", (120, 190, 70))))
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]


def wrap(text, size, maxw):
    """Explicit "\\n" breaks are kept; longer rows are wrapped at maxw."""
    rows = []
    for para in text.split("\n"):
        row = ""
        for word in para.split():
            if row and font(size).getlength(row + " " + word) > maxw:
                rows.append(row)
                row = word
            else:
                row = (row + " " + word).strip()
        rows.append(row)
    return rows


def text_block(text, size, colour, maxw=W - 2 * MARGIN):
    """Centred rows in the game's font with the logo's outline and a soft shadow, shrunk if a single word is too wide."""
    floor = int(size * 0.7)   # rows the config broke by hand shrink a little before they are wrapped again
    while "\n" in text and size > floor and max(font(size).getlength(r) for r in text.split("\n")) > maxw:
        size -= 2
    while size > 30 and max(font(size).getlength(w) for w in text.split()) > maxw:
        size -= 4
    f, stroke, rows = font(size), max(5, size // 9), wrap(text, size, maxw)
    lh, pad = int(size * 1.22), max(5, size // 9) + 24
    img = Image.new("RGBA", (maxw + 2 * pad, lh * len(rows) + 2 * pad), (0, 0, 0, 0))
    sh = img.copy()
    for layer, fill, edge, dy in ((sh, (25, 12, 5, 170), (25, 12, 5, 170), 7), (img, colour, OUTLINE, 0)):
        d = ImageDraw.Draw(layer)
        for n, row in enumerate(rows):
            d.text((img.width / 2, pad + n * lh + lh / 2 + dy), row, font=f, fill=fill, stroke_width=stroke, stroke_fill=edge, anchor="mm")
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), img)


def source(src):
    """A file path, or [clip, seconds]: that moment of a recorded shot."""
    if isinstance(src, str):
        p = Path(src)
        return Image.open(p if p.is_absolute() else ROOT / p).convert("RGB")
    clip, sec = src
    frames = sorted((RAW / clip).glob("f_?????.jpg"))
    assert frames, f"no frames for {clip} in {RAW}"
    return Image.open(frames[min(int(sec * FPS), len(frames) - 1)]).convert("RGB")


def cover_crop(img, w, h, focus=(0.5, 0.5), zoom=1.0):
    """Fill w x h with the image, keeping the focus point as near the centre as the edges allow."""
    s = max(w / img.width, h / img.height) * zoom
    cw, ch = w / s, h / s
    x = min(max(focus[0] * img.width - cw / 2, 0), img.width - cw)
    y = min(max(focus[1] * img.height - ch / 2, 0), img.height - ch)
    return img.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def scrim(y0, y1):
    """A soft dark band behind the text, so it reads over any frame."""
    band = Image.new("L", (1, H), 0)
    fade = 140
    for y in range(H):
        edge = min(y - (y0 - fade), (y1 + fade) - y)
        band.putpixel((0, y), int(120 * min(max(edge / fade, 0), 1)))
    out = Image.new("RGBA", (W, H), (25, 14, 8, 0))
    out.putalpha(band.resize((W, H)))
    return out


def slide(cfg, n, total, warn):
    focus, zoom = cfg.get("focus", (0.5, 0.5)), cfg.get("zoom", 1.0)
    if "images" in cfg:   # two frames stacked: before/after, or one role above the other
        fr = Image.new("RGB", (W, H))
        labels = cfg.get("labels", [])
        for k, src in enumerate(cfg["images"][:2]):
            fr.paste(cover_crop(source(src), W, H // 2, focus, zoom), (0, k * (H // 2)))
        ImageDraw.Draw(fr).rectangle((0, H // 2 - 6, W, H // 2 + 6), fill=TEXT)
        fr = fr.convert("RGBA")
        for k, lab in enumerate(labels[:2]):
            tag = text_block(lab, 64, ACCENT if k == 0 else ACCENT2, 600)
            fr.alpha_composite(tag, ((W - tag.width) // 2, k * (H // 2) + H // 2 - tag.height - 10))
    elif "image" in cfg:
        fr = cover_crop(source(cfg["image"]), W, H, focus, zoom).convert("RGBA")
    else:   # a plain slide: the outline colour with a soft vignette, for a line that needs no picture
        fr = Image.new("RGBA", (W, H), OUTLINE + (255,))
        glow = Image.new("L", (W, H), 0)
        ImageDraw.Draw(glow).ellipse((-200, -100, W + 200, H + 100), fill=70)
        fr.paste(Image.new("RGBA", (W, H), ACCENT + (255,)), (0, 0), glow.filter(ImageFilter.GaussianBlur(220)))

    parts = [text_block(cfg[key], size, col) for key, size, col in (("kicker", 54, TEXT), ("title", cfg.get("title_size", 104), ACCENT),
                                                                    ("text", cfg.get("text_size", 60), TEXT)) if cfg.get(key)]
    logo = None
    if cfg.get("logo") and LOGO.exists():
        logo = Image.open(LOGO).convert("RGBA")
        logo = logo.resize((640, int(640 * logo.height / logo.width)), Image.LANCZOS)
        parts.insert(0, logo)
    if parts:
        gap = -20   # the blocks carry their own padding
        height = sum(p.height for p in parts) + gap * (len(parts) - 1)
        at = cfg.get("at", "center" if "image" not in cfg and "images" not in cfg else "top")
        y = {"top": MARGIN, "center": (H - height) // 2, "bottom": H - MARGIN - height - (70 if cfg.get("swipe") else 0)}[at]
        if height > H - 2 * MARGIN:
            warn(f"slide {n}: the text is taller than the slide. Cut words or split it over two slides")
        if "image" in cfg:
            fr.alpha_composite(scrim(y, y + height))
        for p in parts:
            fr.alpha_composite(p, ((W - p.width) // 2, max(0, y)))
            y += p.height + gap
    if cfg.get("swipe") and total > 1:
        tag = text_block("SWIPE", 50, TEXT, 220)
        x, y = W - MARGIN - tag.width - 30, H - MARGIN - tag.height + 20
        fr.alpha_composite(tag, (x, y))
        cx, cy = x + tag.width - 14, y + tag.height // 2
        d = ImageDraw.Draw(fr)
        d.polygon([(cx - 8, cy - 28), (cx + 28, cy), (cx - 8, cy + 28)], fill=OUTLINE)
        d.polygon([(cx - 2, cy - 17), (cx + 18, cy), (cx - 2, cy + 17)], fill=TEXT)

    words = len(" ".join(str(cfg.get(k, "")) for k in ("kicker", "title", "text")).split())
    if n == 1 and len(cfg.get("title", "").split()) > 8:
        warn("slide 1: the title is over 8 words. The first slide is the hook: one short line")
    if n == 1 and not cfg.get("title"):
        warn("slide 1 has no title: the first slide must say why to stop and swipe")
    if words > 32:
        warn(f"slide {n}: {words} words. One idea a slide, about 25 words at most")
    return fr.convert("RGB")


def make(name):
    cfg = json.loads((ROOT / "posts" / f"{name}.json").read_text(encoding="utf-8"))
    slides = cfg["slides"]
    assert 1 <= len(slides) <= 20, "Instagram takes 1 to 20 slides"
    warn = lambda msg: print(f"  lint {name}: {msg}")
    out = ROOT / "posts" / "out" / name
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.jpg"):
        old.unlink()
    frames = []
    for n, s in enumerate(slides, 1):
        fr = slide(s, n, len(slides), warn)
        fr.save(out / f"{n:02d}.jpg", quality=94)
        frames.append(fr)
    if len(slides) > 1 and not (slides[-1].get("logo") or slides[-1].get("title") or slides[-1].get("text")):
        warn("the last slide says nothing: end on the logo and one soft CTA")
    # the sheet: every slide, and on the first one the 3:4 centre the profile grid shows
    tw, th = W // 3, H // 3
    sheet = Image.new("RGB", (tw * len(frames) + 10 * (len(frames) - 1), th), (20, 20, 20))
    for k, fr in enumerate(frames):
        small = fr.resize((tw, th), Image.LANCZOS)
        if k == 0:
            gw = th * 3 // 4
            ImageDraw.Draw(small).rectangle(((tw - gw) // 2, 0, (tw + gw) // 2 - 1, th - 1), outline=(255, 60, 60), width=2)
        sheet.paste(small, (k * (tw + 10), 0))
    sheet.save(out.parent / f"{name}_sheet.jpg", quality=90)
    print(f"{name}: {len(frames)} slide{'s' * (len(frames) > 1)} -> {out}", flush=True)


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(p.stem for p in (ROOT / "posts").glob("*.json"))
    failed = []
    for name in names:
        try:
            make(name)
        except Exception as e:   # one broken config must not stop the rest
            print(f"{name}: FAILED {type(e).__name__}: {e}", flush=True)
            failed.append(name)
    if failed:
        sys.exit(f"failed: {failed}")
