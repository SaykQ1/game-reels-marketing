# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""The beat grid of a sound, so a reel can be cut to it before the sound is added inside Instagram.

  uv run beats.py sound.mp3 [start_seconds]     (any audio or video file ffmpeg reads)

Prints the tempo and a "beats" line to paste into a reel's config; make.py then takes anchors "B0", "B4", ... for
cuts and punch-ins. start_seconds = where in the file the part used in the reel begins (the app lets the user pick
the part of a song; the reel has to use the same part, so note it in the plan).
It is a plain onset-and-tempo estimate: steady pop and dance tracks come out right, rubato or speech will not.
Check it: the printed beats should sit on the kicks when the reel is played against the sound.
"""
import json, subprocess, sys
import numpy as np

SR, HOP, WIN = 22050, 256, 1024


def beat_grid(path, start=0.0, length=30.0):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(length), "-i", path,
                                   "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    x = np.frombuffer(raw, dtype=np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(x, WIN)[::HOP] * np.hanning(WIN)
    mag = np.log1p(50 * np.abs(np.fft.rfft(frames, axis=1)))
    flux = np.maximum(mag[1:] - mag[:-1], 0).sum(axis=1)   # how much new energy arrives in each frame
    flux = flux - np.convolve(flux, np.ones(43) / 43, mode="same")
    flux = np.maximum(flux, 0)
    fps = SR / HOP
    # tempo: the lag at which the onset curve best repeats, within 70-180 bpm
    ac = np.correlate(flux, flux, mode="full")[len(flux) - 1:]
    lags = np.arange(int(fps * 60 / 180), int(fps * 60 / 70))
    lag = lags[np.argmax(ac[lags])]
    best = max((sum(ac[int(round(k * cand))] for k in (1, 2, 4) if int(round(k * cand)) < len(ac)), cand)
               for cand in np.linspace(lag - 1, lag + 1, 41))[1]   # refine to a fraction of a frame
    bpm = 60 * fps / best
    # phase: the offset whose grid collects the most onset energy
    offsets = np.arange(0, best, 0.5)
    score = [flux[np.clip(np.round(np.arange(o, len(flux), best)).astype(int), 0, len(flux) - 1)].sum() for o in offsets]
    first = offsets[int(np.argmax(score))] / fps
    return bpm, first


if __name__ == "__main__":
    start = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    bpm, first = beat_grid(sys.argv[1], start)
    print(f"{bpm:.1f} bpm, first beat at {first:.2f}s (from {start:.1f}s into the file)")
    print('"beats": ' + json.dumps({"bpm": round(float(bpm), 2), "offset": round(float(first), 3)}))
