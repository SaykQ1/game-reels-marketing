"""Look at a rendered reel the way a scroller meets it, before it is posted.

  python qa.py renders/day_01.mp4 [...]   ->  renders/qa/day_01_open.jpg   the first 3 s, a frame every 0.5 s
                                              renders/qa/day_01_strip.jpg  the whole reel, a frame a second
Both shade what Instagram's own UI covers (the top bar; the username, caption and audio at the bottom; the buttons
on the right). Text or a face under the shade must move. Check the opening sheet first: frame 1 has to make sense
and be worth stopping for on its own, with the sound off.
"""
import subprocess, sys
from pathlib import Path

# the covered areas on a 1080x1920 reel, as ffmpeg drawbox filters (kept in step with SAFE_Y in make.py)
SHADE = ",".join(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=red@0.28:t=fill" for x, y, w, h in
                 ((0, 0, 1080, 250), (0, 1500, 1080, 420), (960, 1000, 120, 500)))


def sheet(video, out, select, cols, width):
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf",
                           f"{select},{SHADE},scale={width}:-2,tile={cols}x1", "-frames:v", "1", "-fps_mode", "passthrough", str(out)])


for arg in sys.argv[1:]:
    video = Path(arg)
    length = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)]))
    qa = video.parent / "qa"
    qa.mkdir(exist_ok=True)
    sheet(video, qa / f"{video.stem}_open.jpg", "select='lt(n,105)*not(mod(n,15))'", 7, 360)
    sheet(video, qa / f"{video.stem}_strip.jpg", "fps=1", int(length) + 1, 216)
    print(f"{video.name}: {length:.1f}s -> {qa / (video.stem + '_open.jpg')}, {video.stem}_strip.jpg")
