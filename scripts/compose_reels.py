# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""Thirty background tracks for the 30 daily reels (REELS_30.md), one per day, synthesised in code, no samples.

Same family as the trailer theme (Marketing/trailer/music/compose.py): soft, warm, wooden. The instruments are copied
from there (guitar pluck, kalimba, marimba, bell, flute, pad, bass, shaker, pot, droplets, birds, breeze) plus a few
simple approximations the reel moods ask for: felt piano, harp, ukulele, mandolin, pizzicato and bowed strings,
cello, clarinet, bassoon, celesta, music box, vibraphone, electric piano, ocarina, upright bass and brushes.

Every track is its own composition: key and mode, tempo, metre, progression, lead, accompaniment, bass line,
percussion and texture all come from its entry in TRACKS. The lead melody is written by a small motif-based
melody writer (chord tones on strong beats, stepwise passing notes, phrases in an A B A C / A B D E form).
Day 29 plays the trailer's celebration theme in a new arrangement.

Every file: 48 kHz stereo 16-bit, 32 s, 0.5 s fade-in. The final chord lands at about 28-29 s and rings out.
Peak about -1 dBFS, RMS matched to -13.5 dBFS (dense tracks peak a little under -1 dBFS).

Run:  uv run compose_reels.py          -> track_01.wav ... track_30.wav + tracks.json
      uv run compose_reels.py 5 12     -> only those tracks (tracks.json is always written whole)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt

SR = 48000
LENGTH = 32.0
N = int(LENGTH * SR)
OUT = Path(os.environ.get("REELS_DIR", Path.cwd())).resolve() / "music"   # <reels folder>/music
OUT.mkdir(parents=True, exist_ok=True)
TARGET_RMS_DB = -13.5
PEAK = 10 ** (-1 / 20)
rng = np.random.default_rng(0)  # re-seeded per track


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(length):
    return np.arange(max(1, int(length * SR))) / SR


def attack(t, a):
    return np.clip(t / a, 0, 1)


def release(t, dur, r):
    return np.where(t > dur, np.clip(1 - (t - dur) / r, 0, 1), 1.0)


# ---------------------------------------------------------------- mixer

class Mix:
    def __init__(self):
        self.dry = np.zeros((2, N))
        self.wet = np.zeros((2, N))

    def place(self, sig, t, gain, pan=0.0, rev=0.2):
        i = int(round(t * SR))
        if i < 0:
            sig, i = sig[-i:], 0
        if i >= N or len(sig) == 0:
            return
        sig = sig[: N - i]
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        n = len(sig)
        self.dry[0, i:i + n] += sig * gain * l
        self.dry[1, i:i + n] += sig * gain * r
        self.wet[0, i:i + n] += sig * gain * l * rev
        self.wet[1, i:i + n] += sig * gain * r * rev

    def stereo(self, ch, sig, t, wet=0.5):
        i = int(round(t * SR))
        if i >= N:
            return
        n = min(len(sig), N - i)
        self.dry[ch, i:i + n] += sig[:n]
        self.wet[ch, i:i + n] += sig[:n] * wet


# ---------------------------------------------------------------- instruments (trailer palette)

def pluck(f, dur, pos=0.2, decay=1.0, nh=16):
    """Nylon-ish plucked string: harmonics that die faster the higher they are, plucked near the bridge."""
    t = tt(dur + 1.6 * decay)
    out = np.zeros_like(t)
    norm = 0
    for k in range(1, nh):
        fk = f * k * (1 + 0.0003 * k * k)
        if fk > SR / 2.3:
            break
        a = abs(np.sin(np.pi * k * pos)) / k ** 1.2
        d = (1.8 + 1.5 * k) * (f / 220) ** 0.4 / decay
        out += a * np.exp(-d * t) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28))
        norm += a
    out /= max(norm, 1e-9)
    out *= attack(t, 0.003)
    return out * np.where(t > dur, np.exp(-(t - dur) * 6), 1.0)


def marimba(f, dur=0):
    t = tt(1.6)
    s = (f / 440) ** 0.4
    out = (1.0 * np.exp(-3.2 * s * t) * np.sin(2 * np.pi * f * t)
           + 0.30 * np.exp(-11 * s * t) * np.sin(2 * np.pi * f * 3.93 * t)
           + 0.10 * np.exp(-28 * s * t) * np.sin(2 * np.pi * f * 9.2 * t))
    click = rng.normal(0, 1, len(t)) * np.exp(-t * 900) * 0.15
    return (out + click) * attack(t, 0.0015) / 1.3


def bell(f, decay=1.0, partials=((1, 1, 1.4), (2.76, 0.45, 3.2), (5.40, 0.22, 6.5), (8.93, 0.10, 11))):
    """Glockenspiel / music box / chime."""
    t = tt(2.5 * decay)
    out = np.zeros_like(t)
    for ratio, a, d in partials:
        if f * ratio < SR / 2.3:
            out += a * np.exp(-d / decay * t) * np.sin(2 * np.pi * f * ratio * t)
    return out * attack(t, 0.001) / 1.6


def pad(mx, notes, t0, dur, gain, a=0.35, rel=1.0, wet=0.5, bright=0.6, cents=((-7, 2), (-2, 7))):
    """Warm detuned pad straight into the stereo buses (left and right voices detuned apart)."""
    t = tt(dur + rel)
    env = (attack(t, a) * release(t, dur, rel)) ** 1.5
    for ch, cs in enumerate(cents):
        sig = np.zeros_like(t)
        for m in notes:
            for c in cs:
                f = hz(m) * 2 ** (c / 1200)
                ph = rng.uniform(0, 6.28)
                for k in range(1, 9):
                    sig += (np.exp(-bright * k) / k) * np.sin(2 * np.pi * f * k * t + ph * k)
        sig *= env * gain / (len(notes) * len(cs))
        mx.stereo(ch, sig, t0, wet)


def bass(f, dur):
    t = tt(dur + 0.1)
    out = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    env = attack(t, 0.006) * (0.55 + 0.45 * np.exp(-2.5 * t))
    env *= release(t, dur, 0.1)
    return out * env / 1.4


def kick():
    t = tt(0.4)
    f = 48 + 75 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 8) + rng.normal(0, 1, len(t)) * np.exp(-t * 400) * 0.1


SOS_SNAP = butter(2, [1400, 4500], btype="band", fs=SR, output="sos")
SOS_HI = butter(2, 6500, btype="high", fs=SR, output="sos")
SOS_BREATH = butter(2, [900, 5500], btype="band", fs=SR, output="sos")
SOS_BREEZE = butter(2, 700, fs=SR, output="sos")
SOS_LEAVES = butter(2, [2500, 9000], btype="band", fs=SR, output="sos")
SOS_BIRD = butter(2, 1500, btype="high", fs=SR, output="sos")
SOS_BRUSH = butter(2, [1800, 8000], btype="band", fs=SR, output="sos")
SOS_THUMP = butter(2, 400, fs=SR, output="sos")


def snap():
    t = tt(0.22)
    n = sosfilt(SOS_SNAP, rng.normal(0, 1, len(t))) * np.exp(-t * 32)
    body = np.sin(2 * np.pi * 210 * t) * np.exp(-t * 40) * 0.4
    return (n * 1.8 + body) * attack(t, 0.0008)


def shaker():
    t = tt(0.09)
    return sosfilt(SOS_HI, rng.normal(0, 1, len(t))) * attack(t, 0.006) * np.exp(-t * 50) * 2.2


def kalimba(f, dur=0):
    t = tt(2.2)
    out = (np.exp(-2.0 * t) * np.sin(2 * np.pi * f * t)
           + 0.22 * np.exp(-9 * t) * np.sin(2 * np.pi * f * 5.95 * t)
           + 0.10 * np.exp(-5 * t) * np.sin(2 * np.pi * f * 2.0 * t))
    thump = sosfilt(SOS_BREEZE, rng.normal(0, 1, len(t))) * np.exp(-t * 250) * 0.6
    return (out + thump) * attack(t, 0.002) / 1.2


def flute(f, dur):
    t = tt(dur + 0.2)
    vib = 1 + 0.005 * np.sin(2 * np.pi * 5.3 * t) * np.clip((t - 0.2) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph) + 0.03 * np.sin(4 * ph)
    breath = sosfilt(SOS_BREATH, rng.normal(0, 1, len(t))) * 0.07
    chiff = sosfilt(SOS_BREATH, rng.normal(0, 1, len(t))) * np.exp(-t * 60) * 0.25
    env = attack(t, 0.045) * (0.85 + 0.15 * np.clip(t / max(dur, 0.1), 0, 1))
    env *= release(t, dur, 0.15)
    return (tone + breath) * env / 1.3 + chiff * attack(t, 0.004)


def pot(f=640):
    """A stick on a terracotta pot."""
    t = tt(0.35)
    out = (np.exp(-20 * t) * np.sin(2 * np.pi * f * t) + 0.5 * np.exp(-32 * t) * np.sin(2 * np.pi * f * 2.32 * t)
           + 0.25 * np.exp(-55 * t) * np.sin(2 * np.pi * f * 4.25 * t))
    click = sosfilt(SOS_SNAP, rng.normal(0, 1, len(t))) * np.exp(-t * 110) * 0.9
    return (out + click) * attack(t, 0.0006) / 1.4


def droplet(f):
    """A water drop from the can: a quick upward pitch blip into a soft bell."""
    t = tt(0.9)
    fr = f * (0.7 + 0.3 * (1 - np.exp(-t * 45)))
    blip = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 16)
    b = bell(f, 0.5)
    b = np.pad(b, (0, max(0, len(t) - len(b))))[: len(t)]
    return (blip + 0.5 * b) * attack(t, 0.0008) / 1.2


def chirp(f0, f1, length, warble=0.0):
    t = tt(length)
    x = t / length
    f = (f0 + (f1 - f0) * x) * (1 + warble * np.sin(2 * np.pi * 55 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.sin(np.pi * x) ** 2
    return (np.sin(ph) + 0.12 * np.sin(2 * ph)) * env


def bird(kind):
    parts = []

    def gap(s):
        return np.zeros(int(s * SR))

    def j():
        return rng.uniform(0.94, 1.06)

    if kind == "tweet":
        for _ in range(rng.integers(2, 4)):
            parts += [chirp(4300 * j(), 2900 * j(), 0.055), gap(0.05)]
    elif kind == "whistle":
        parts += [chirp(3300 * j(), 3350 * j(), 0.28), gap(0.06), chirp(2700 * j(), 2650 * j(), 0.3)]
    elif kind == "robin":
        for i in range(9):
            hi = 3700 if i % 2 else 3000
            parts += [chirp(hi * j(), (hi + rng.uniform(-500, 600)) * j(), rng.uniform(0.05, 0.1), 0.03), gap(0.025)]
        parts += [chirp(3800, 2600, 0.18, 0.02)]
    elif kind == "trill":
        for _ in range(12):
            parts += [chirp(5200 * j(), 4600 * j(), 0.03), gap(0.012)]
    return sosfilt(SOS_BIRD, np.concatenate(parts))


def breeze(mx, t0, length, gain):
    t = tt(length)
    edge = np.clip(np.minimum(t, length - t) / 1.5, 0, 1)
    for ch in range(2):
        mod = 0.6 + 0.4 * np.sin(2 * np.pi * (0.11 + 0.03 * ch) * t + ch) * np.sin(2 * np.pi * 0.23 * t + 2 * ch)
        wind = sosfilt(SOS_BREEZE, rng.normal(0, 1, len(t))) * 2.5
        rustle = sosfilt(SOS_LEAVES, rng.normal(0, 1, len(t))) * np.clip(mod - 0.55, 0, 1) * 0.5
        mx.stereo(ch, (wind * mod + rustle) * edge * gain, t0, 0.0)


# ---------------------------------------------------------------- added approximations (same soft, wooden style)

def piano(f, dur):
    """Soft felt piano: two slightly detuned strings, stretched partials, two-stage decay, a muffled hammer."""
    t = tt(dur + 2.2)
    out = np.zeros_like(t)
    norm = 0
    sc = (f / 262) ** 0.5
    for k in range(1, 13):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > SR / 2.5:
            break
        a = (abs(np.sin(np.pi * k / 7.3)) + 0.15) / k ** 1.6
        d = (0.5 + 0.55 * k) * sc
        env = 0.65 * np.exp(-d * 2.2 * t) + 0.35 * np.exp(-d * 0.35 * t)
        ph = rng.uniform(0, 6.28)
        out += a * env * (np.sin(2 * np.pi * fk * t + ph) + np.sin(2 * np.pi * fk * 1.0007 * t + ph))
        norm += 2 * a
    out /= norm
    hammer = sosfilt(SOS_THUMP, rng.normal(0, 1, len(t))) * np.exp(-t * 180) * 0.25
    return (out + hammer) * attack(t, 0.0025) * np.where(t > dur, np.exp(-(t - dur) * 5), 1.0)


def harp(f, dur=0):
    return pluck(f, max(dur, 1.8), pos=0.45, decay=2.2, nh=10) * 1.1


def ukulele(f, dur=0):
    return pluck(f, min(dur, 0.5) + 0.25, pos=0.13, decay=0.55, nh=14)


def mandolin(f, dur=0):
    """Double course: two bright strings a few cents apart."""
    a = pluck(f, 0.5, pos=0.1, decay=0.6, nh=16)
    b = pluck(f * 2 ** (4 / 1200), 0.5, pos=0.1, decay=0.6, nh=16)
    b = np.concatenate([np.zeros(int(0.006 * SR)), b])[: len(a)]
    return (a + b) * 0.55


def ambguitar(f, dur):
    """A volume-swelled guitar note: no pick attack, long bloom (ambient guitar)."""
    s = pluck(f, dur + 1.0, pos=0.25, decay=2.5, nh=12)
    t = tt(len(s) / SR)
    return s * np.clip(t / 0.28, 0, 1) ** 2 * 1.4


def pizz(f, dur=0):
    """Pizzicato string: short, round, a little body thump."""
    t = tt(0.75)
    out = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k
        if fk > SR / 2.5:
            break
        out += (abs(np.sin(np.pi * k * 0.3)) / k ** 1.5) * np.exp(-(6 + 5 * k) * (f / 300) ** 0.3 * t) \
            * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28))
    thump = sosfilt(SOS_THUMP, rng.normal(0, 1, len(t))) * np.exp(-t * 120) * 0.3
    return (out + thump) * attack(t, 0.002) * 1.3


def _bowed(f, dur, voices, bright, att, vib_depth=0.004, nh=14):
    t = tt(dur + 0.45)
    out = np.zeros_like(t)
    for c in voices:
        fv = f * 2 ** (c / 1200)
        vib = 1 + vib_depth * np.sin(2 * np.pi * (5.2 + rng.uniform(-0.3, 0.3)) * t + rng.uniform(0, 6)) \
            * np.clip((t - 0.25) / 0.4, 0, 1)
        ph = 2 * np.pi * np.cumsum(fv * vib) / SR + rng.uniform(0, 6.28)
        for k in range(1, nh + 1):
            if fv * k > SR / 2.5:
                break
            out += (np.exp(-k / bright) / k) * np.sin(k * ph)
    out /= len(voices)
    bow = sosfilt(SOS_BREATH, rng.normal(0, 1, len(t))) * 0.012
    env = attack(t, att) ** 1.5 * release(t, dur, 0.4)
    return (out + bow) * env


def strings(f, dur):
    """A small bowed-string section (violins / violas): three detuned voices, slow bow."""
    return _bowed(f, dur, (-8, 0, 7), bright=3.5, att=0.22)


def violin(f, dur):
    return _bowed(f, dur, (0,), bright=4.0, att=0.12, vib_depth=0.005)


def cello(f, dur):
    return _bowed(f, dur, (-4, 4), bright=5.0, att=0.15, nh=18)


def bassoon(f, dur):
    """Double reed: harmonics shaped by two nasal formants (about 450 and 1150 Hz)."""
    t = tt(dur + 0.12)
    vib = 1 + 0.003 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.2) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    out = np.zeros_like(t)
    norm = 0
    for k in range(1, 22):
        fk = f * k
        if fk > 5000:
            break
        a = np.exp(-((fk - 450) / 330) ** 2) + 0.45 * np.exp(-((fk - 1150) / 450) ** 2) + 0.12 / k
        out += a * np.sin(k * ph)
        norm += a
    out /= norm
    reed = sosfilt(SOS_BREATH, rng.normal(0, 1, len(t))) * 0.02
    env = attack(t, 0.03) * release(t, dur, 0.07)
    return (out * 1.6 + reed) * env


def clarinet(f, dur):
    """Odd harmonics strong, even ones faint; a breathy start."""
    t = tt(dur + 0.15)
    vib = 1 + 0.002 * np.sin(2 * np.pi * 5 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    out = np.zeros_like(t)
    for k in range(1, 14):
        if f * k > 6000:
            break
        a = (1.0 / k if k % 2 else 0.07 / k) * np.exp(-k / 9)
        out += a * np.sin(k * ph)
    breath = sosfilt(SOS_BREATH, rng.normal(0, 1, len(t))) * 0.03
    env = attack(t, 0.04) * release(t, dur, 0.1)
    return (out * 1.2 + breath) * env


def ocarina(f, dur):
    t = tt(dur + 0.2)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.07 * np.sin(2 * ph) + 0.035 * np.sin(3 * ph)
    breath = sosfilt(SOS_BREATH, rng.normal(0, 1, len(t))) * 0.035
    env = attack(t, 0.06) * release(t, dur, 0.15)
    return (tone + breath) * env


def celesta(f, dur=0):
    t = tt(2.4)
    out = (np.exp(-1.3 * t) * np.sin(2 * np.pi * f * t)
           + 0.16 * np.exp(-4 * t) * np.sin(2 * np.pi * f * 3.0 * t)
           + 0.10 * np.exp(-7 * t) * np.sin(2 * np.pi * f * 4.07 * t))
    thump = sosfilt(SOS_BREEZE, rng.normal(0, 1, len(t))) * np.exp(-t * 300) * 0.3
    return (out + thump) * attack(t, 0.002) / 1.2


def musicbox(f, dur=0):
    t = tt(1.8)
    out = (np.exp(-2.4 * t) * np.sin(2 * np.pi * f * t)
           + 0.25 * np.exp(-6 * t) * np.sin(2 * np.pi * f * 3.0 * t)
           + 0.10 * np.exp(-11 * t) * np.sin(2 * np.pi * f * 5.8 * t))
    tick = sosfilt(SOS_SNAP, rng.normal(0, 1, len(t))) * np.exp(-t * 600) * 0.2
    return (out + tick) * attack(t, 0.0008) / 1.2


def glock(f, dur=0):
    return bell(f, 0.8)


def vibes(f, dur):
    t = tt(dur + 1.8)
    trem = 1 - 0.22 * (0.5 + 0.5 * np.sin(2 * np.pi * 4.6 * t))
    out = (np.sin(2 * np.pi * f * t) + 0.22 * np.exp(-3 * t) * np.sin(2 * np.pi * f * 4.0 * t)
           + 0.05 * np.exp(-9 * t) * np.sin(2 * np.pi * f * 10.0 * t))
    env = np.exp(-1.0 * t) * attack(t, 0.002) * np.where(t > dur + 0.3, np.exp(-(t - dur - 0.3) * 5), 1.0)
    return out * env * trem


def epiano(f, dur):
    """Two-operator FM tine piano, mellow."""
    t = tt(dur + 1.6)
    idx = 1.4 * np.exp(-5 * t) + 0.25
    out = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    tine = 0.10 * np.exp(-14 * t) * np.sin(2 * np.pi * min(f * 7, 9000) * t)
    env = (0.6 * np.exp(-1.6 * t) + 0.4 * np.exp(-0.5 * t)) * attack(t, 0.002)
    env *= np.where(t > dur, np.exp(-(t - dur) * 6), 1.0)
    return (out + tine) * env * 0.9


def upright(f, dur):
    t = tt(dur + 0.4)
    out = np.zeros_like(t)
    for k in range(1, 8):
        out += (1 / k ** 1.6) * np.exp(-(1.6 + 1.4 * k) * t) * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6))
    thump = sosfilt(SOS_THUMP, rng.normal(0, 1, len(t))) * np.exp(-t * 90) * 0.25
    return (out + thump) * attack(t, 0.004) * np.where(t > dur, np.exp(-(t - dur) * 10), 1.0)


def brush(length=0.16):
    t = tt(length + 0.05)
    env = np.clip(t / 0.03, 0, 1) * np.exp(-np.clip(t - 0.03, 0, None) * 18)
    return sosfilt(SOS_BRUSH, rng.normal(0, 1, len(t))) * env


# name: (function(f, dur), gain, reverb send, low midi, high midi, label)
INST = {
    "guitar": (lambda f, d: pluck(f, d), 0.34, 0.25, 59, 79, "nylon guitar"),
    "kalimba": (kalimba, 0.40, 0.4, 64, 86, "kalimba"),
    "marimba": (marimba, 0.42, 0.3, 60, 84, "marimba"),
    "flute": (flute, 0.20, 0.4, 67, 84, "flute"),
    "lowflute": (flute, 0.22, 0.4, 62, 77, "alto flute"),
    "piano": (piano, 0.42, 0.35, 60, 82, "felt piano"),
    "harp": (harp, 0.36, 0.45, 60, 84, "harp"),
    "ukulele": (ukulele, 0.36, 0.25, 64, 81, "ukulele"),
    "mandolin": (mandolin, 0.30, 0.25, 64, 81, "mandolin"),
    "ambguitar": (ambguitar, 0.30, 0.7, 59, 79, "swelled ambient guitar"),
    "lofiguitar": (lambda f, d: pluck(f, d, pos=0.28, decay=0.9, nh=9), 0.38, 0.3, 57, 76, "lo-fi guitar"),
    "pizz": (pizz, 0.44, 0.3, 57, 79, "pizzicato strings"),
    "strings": (strings, 0.24, 0.45, 60, 81, "string section"),
    "violin": (violin, 0.20, 0.45, 64, 84, "violin"),
    "cello": (cello, 0.24, 0.4, 45, 65, "cello"),
    "bassoon": (bassoon, 0.30, 0.3, 45, 65, "bassoon"),
    "clarinet": (clarinet, 0.20, 0.35, 57, 79, "clarinet"),
    "ocarina": (ocarina, 0.24, 0.4, 64, 81, "ocarina"),
    "celesta": (celesta, 0.36, 0.45, 69, 88, "celesta"),
    "musicbox": (musicbox, 0.30, 0.45, 74, 91, "music box"),
    "glock": (glock, 0.24, 0.4, 76, 93, "glockenspiel"),
    "vibes": (vibes, 0.28, 0.35, 60, 81, "vibraphone"),
    "epiano": (epiano, 0.34, 0.3, 57, 79, "electric piano"),
}


# ---------------------------------------------------------------- harmony

NOTE = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "dorian": [0, 2, 3, 5, 7, 9, 10], "aeolian": [0, 2, 3, 5, 7, 8, 10]}
ROMAN = ["vii", "iii", "vi", "iv", "ii", "v", "i"]
DEG = {"i": 0, "ii": 1, "iii": 2, "iv": 3, "v": 4, "vi": 5, "vii": 6}


class Key:
    def __init__(self, tonic, mode):
        self.pc = NOTE[tonic]
        self.sc = SCALES[mode]
        self.base = 60 + self.pc if self.pc <= 5 else 48 + self.pc  # tonic midi, 54..65

    def midi(self, idx):
        o, d = divmod(idx, 7)
        return self.base + 12 * o + self.sc[d]

    def idx_range(self, lo, hi):
        ids = [i for i in range(-40, 50) if lo <= self.midi(i) <= hi]
        return ids[0], ids[-1]


def parse_chord(name):
    """'IV9' -> scale-degree tones. Suffixes: 7, 9 (7+9), a9 (add9), 6, s4, s2. All diatonic."""
    low = name.lower()
    for r in ROMAN:
        if low.startswith(r):
            d, rest = DEG[r], name[len(r):]
            break
    else:
        raise ValueError(name)
    tones = [d, d + 2, d + 4]
    if "s4" in rest:
        tones[1] = d + 3
    if "s2" in rest:
        tones[1] = d + 1
    if "9" in rest and "a9" not in rest:
        tones += [d + 6, d + 8]
    elif "7" in rest:
        tones += [d + 6]
    if "a9" in rest:
        tones += [d + 8]
    if "6" in rest:
        tones += [d + 5]
    return {"name": name, "root": d, "tones": sorted(tones), "pcs": {x % 7 for x in tones}}


def voicing(key, ch, center, n=None, prev=None):
    tones = ch["tones"][:n] if n else ch["tones"]
    best, score = None, 1e9
    for r in range(len(tones)):
        order = tones[r:] + [x + 7 for x in tones[:r]]
        for o in range(-4, 4):
            v = [key.midi(x + 7 * o) for x in order]
            s = abs(np.mean(v) - center)
            if prev is not None and len(prev) == len(v):
                s += 0.5 * np.mean(np.abs(np.array(v) - np.array(prev)))
            if s < score:
                best, score = v, s
    return best


def spread(key, ch, low, n):
    """Guitar-ish voicing: root at or above `low`, then chord tones upward, skipping the third in the bottom."""
    r = ch["root"]
    while key.midi(r) < low:
        r += 7
    while key.midi(r - 7) >= low:
        r -= 7
    out = [key.midi(r)]
    i = r + 1
    skip_third = True
    while len(out) < n:
        if i % 7 in ch["pcs"]:
            if skip_third and (i - r) == 2:
                skip_third = False
            else:
                out.append(key.midi(i))
        i += 1
    return out


def bass_midi(key, idx, lo=38, hi=51):
    m = key.midi(idx)
    while m >= hi:
        m -= 12
    while m < lo:
        m += 12
    return m


# ---------------------------------------------------------------- melody writer

CELLS = {
    "calm": [[(0, 2), (2, 2)], [(0, 3), (3, 1)], [(0, 1), (1, 1), (2, 2)], [(0, 1.5), (1.5, .5), (2, 2)],
             [(0, 2), (2, 1), (3, 1)], [(1, 1), (2, 2)], [(0, 1), (1, 3)], [(0, 2.5), (2.5, .5), (3, 1)]],
    "medium": [[(0, 1), (1, .5), (1.5, .5), (2, 2)], [(0, .5), (.5, .5), (1, 1), (2, 1.5), (3.5, .5)],
               [(0, 1.5), (1.5, .5), (2, 1), (3, 1)], [(0, 1), (1, 1), (2, 1), (3, 1)], [(.5, .5), (1, 1), (2, 2)],
               [(0, 2), (2, .5), (2.5, .5), (3, 1)], [(0, 1), (1.5, .5), (2, 2)], [(0, 1.5), (1.5, 1.5), (3, 1)]],
    "bouncy": [[(0, .5), (.5, .5), (1, 1), (2, .5), (2.5, .5), (3, 1)], [(0, 1), (1.5, .5), (2, 1), (3, 1)],
               [(0, .5), (1, .5), (1.5, .5), (2, 2)], [(0, .75), (.75, .25), (1, 1), (2, 1), (3, 1)],
               [(0, .5), (.5, .5), (1, .5), (1.5, .5), (2, 2)], [(0, 1), (1, .5), (1.5, 1), (2.5, .5), (3, 1)],
               [(0, .5), (.5, 1), (1.5, .5), (2, 1), (3, 1)]],
    "waltz": [[(0, 2), (2, 1)], [(0, 1), (1, 1), (2, 1)], [(0, 3)], [(0, 1.5), (1.5, .5), (2, 1)], [(0, 1), (1, 2)],
              [(0, 2), (2, .5), (2.5, .5)]],
}
CADENCE = {4: [[(0, 2), (2, 2)], [(0, 1), (1, 1), (2, 2)], [(0, 3), (3, 1)], [(0, 1.5), (1.5, .5), (2, 2)]],
           3: [[(0, 2), (2, 1)], [(0, 3)], [(0, 1), (1, 2)]]}
FORM = "ABACABDE"


def nearest_ct(q, pcs, lo, hi):
    for o in (0, -1, 1, -2, 2, -3, 3):
        x = q + o
        if x % 7 in pcs and lo <= x <= hi:
            return x
    for o in range(4, 14):
        for x in (q - o, q + o):
            if x % 7 in pcs and lo <= x <= hi:
                return x
    return q


def write_melody(key, chords, lead_bars, meter, pool, lo, hi, final_bar):
    """-> list of (bar, beat, beats, idx). Chord tones on strong beats and long notes, steps in between."""
    strong = {0, 2} if meter == 4 else {0}
    cells = CELLS[pool]
    pick = rng.choice(len(cells), size=4, replace=False)
    cad = CADENCE[meter][rng.integers(len(CADENCE[meter]))]
    motifs = {}
    mid = (lo + hi) // 2 - 1
    p = nearest_ct(mid + int(rng.integers(-1, 2)), chords[lead_bars[0]]["pcs"], lo, hi)
    notes = []
    for i, bar in enumerate(lead_bars):
        L = "E" if i == len(lead_bars) - 1 else FORM[i % 8]
        cell = cad if L == "E" else cells[pick["ABCD".index(L)]]
        pcs = chords[bar]["pcs"]
        pos = i % 4
        d = 1 if pos < 2 else -1
        if rng.random() < 0.25:
            d = -d
        if p > hi - 2:
            d = -1
        if p < lo + 2:
            d = 1

        def must_ct(b, dur):
            return b in strong or dur >= 1

        if L in motifs:
            deltas = motifs[L]
            start = nearest_ct(p + int(rng.choice([-2, -1, 1, 2])), pcs, lo, hi)
            seq = [start + x for x in deltas]
            shift = 0
            while max(seq) + shift > hi:
                shift -= 7
            while min(seq) + shift < lo:
                shift += 7
            seq = [x + shift for x in seq]
            seq = [nearest_ct(x, pcs, lo, hi) if must_ct(b, du) else x for x, (b, du) in zip(seq, cell)]
        else:
            seq = []
            q = p
            for j, (b, du) in enumerate(cell):
                if j == 0:
                    q = nearest_ct(q + d * int(rng.choice([0, 1, 1, 2])), pcs, lo, hi)
                elif must_ct(b, du):
                    q = nearest_ct(q + d * int(rng.choice([1, 2, 2, 3])), pcs, lo, hi)
                else:
                    q = q + int(rng.choice([d, d, d, -d, 2 * d]))
                if q > hi:
                    q, d = q - 2, -1
                if q < lo:
                    q, d = q + 2, 1
                seq.append(q)
            if L != "E":
                motifs[L] = [x - seq[0] for x in seq]
        for (b, du), x in zip(cell, seq):
            notes.append((bar, b, du, x))
        p = seq[-1]
    # resolve: the tonic nearest the last note, held in the final bar
    tonics = [x for x in range(lo, hi + 1) if x % 7 == 0]
    last = min(tonics, key=lambda x: abs(x - p)) if tonics else p
    notes.append((final_bar, 0, meter, last))
    return notes


# ---------------------------------------------------------------- accompaniment patterns

ARP = {  # (beat, voice index)
    "up8": [(e * .5, v) for e, v in enumerate([0, 1, 2, 3, 2, 1, 2, 3])],
    "travis": [(e * .5, v) for e, v in enumerate([0, 3, 1, 4, 0, 3, 2, 4])],
    "wave": [(e * .5, v) for e, v in enumerate([0, 1, 2, 3, 4, 3, 2, 1])],
    "quarters": [(0, 0), (1, 2), (2, 1), (3, 3)],
    "sparse": [(0, 0), (1.5, 2), (2, 1), (3, 3)],
    "halfnotes": [(0, 0), (1, 2), (2, 3), (3, 2)],
    "dotted": [(0, 0), (.75, 2), (1.5, 1), (2, 3), (2.75, 2), (3.5, 1)],
    "waltz6": [(e * .5, v) for e, v in enumerate([0, 2, 3, 4, 3, 2])],
    "waltz3": [(0, 0), (1, 2), (2, 3)],
    "harp": [(e * .5, v) for e, v in enumerate([0, 1, 2, 3, 4, 5, 4, 3])],
}
STRUM = {  # (beat, down?, gain)
    "folk": [(0, 1, 1), (1, 1, .6), (1.5, 0, .45), (2.5, 0, .45), (3, 1, .65), (3.5, 0, .4)],
    "half": [(0, 1, 1), (2, 1, .75)],
    "whole": [(0, 1, 1)],
    "island": [(0, 1, 1), (1, 1, .55), (1.5, 0, .4), (2, 0, .35), (2.5, 1, .6), (3, 1, .5), (3.5, 0, .4)],
    "push": [(0, 1, 1), (1.5, 1, .6), (2.5, 0, .45), (3, 1, .55)],
    "waltz": [(0, 1, .9), (1, 0, .45), (2, 0, .45)],
}
BLOCK = {  # (beat, beats)
    "whole": [(0, 4)], "halves": [(0, 2), (2, 2)], "charleston": [(0, 1.5), (1.5, 2.5)],
    "offbeat": [(.5, .35), (1.5, .35), (2.5, .35), (3.5, .35)], "jazz": [(0, .9), (1.5, .4), (2.5, 1.3)],
    "waltz23": [(1, .8), (2, .8)], "dotwhole": [(0, 3)], "twofour": [(1, .45), (3, .45)],
    "lofi": [(0, 1.4), (1.5, 2.0)],
}
BASS = {  # (beat, beats, degree offset from root)
    "whole": [(0, 3.8, 0)], "halves": [(0, 1.9, 0), (2, 1.9, 4)], "folk": [(0, 1.5, 0), (2, 1.5, 4)],
    "trailer": [(0, 1.4, 0), (1.5, .45, 0), (2, .9, 0), (3, .8, 4)], "pulse": [(0, .9, 0), (1, .9, 0), (2, .9, 4), (3, .9, 0)],
    "oompah": [(0, .5, 0), (2, .5, 4)], "waltz": [(0, 2.6, 0)], "waltzfive": [(0, 1.8, 0), (2, .9, 4)],
    "syncop": [(0, 1.4, 0), (1.5, .4, 0), (2.5, 1.4, 4)], "lofi": [(0, 1.8, 0), (2.5, 1.2, 0)],
}


# ---------------------------------------------------------------- the 30 tracks

TRACKS = {
    1: dict(mood="warm acoustic, medium tempo", key="G", bpm=92, prog=["I", "V", "vi", "IV"], cad="V", final="Ia9",
            lead="guitar", lead2="flute", lead_mode="alt2", cells="medium",
            comp=[("arp", "guitar", "travis", 0.16), ("pad", 0.45)], bass="trailer", perc="pot", birds=4, breeze=0.02),
    2: dict(mood="gentle piano/kalimba, slow", key="Eb", bpm=72, prog=["I", "iii7", "IV", "I"], cad="V", final="I7",
            lead="piano", lead2="kalimba", lead_mode="alt2", cells="calm",
            comp=[("block", "piano", "halves", 0.12, 58), ("pad", 0.4)], bass="whole", perc="none", drops=True, birds=2),
    3: dict(mood="soft, smiling, light percussion", key="A", bpm=104, prog=["I", "IV", "ii7", "V"], cad="V", final="Ia9",
            lead="ocarina", cells="medium",
            comp=[("strum", "guitar", "push", 0.10), ("pad", 0.3)], bass="folk", perc="shaker", birds=3),
    4: dict(mood="music-box/celesta, slow", key="F", bpm=70, prog=["I", "iii", "vi", "IV"], cad="V", final="Ia9",
            lead="celesta", cells="calm",
            comp=[("arp", "harp", "quarters", 0.13), ("pad", 0.5)], bass="whole", perc="none", breeze=0.015),
    5: dict(mood="bouncy marimba", key="C", bpm=116, prog=["I", "vi", "IV", "V"], cad="V", final="I",
            lead="marimba", cells="bouncy",
            comp=[("block", "marimba", "offbeat", 0.11, 62), ("pad", 0.25)], bass="oompah", perc="full", birds=2),
    6: dict(mood="playful pizzicato", key="D", bpm=108, prog=["I", "ii", "V", "vi"], cad="V", final="I",
            lead="pizz", cells="bouncy", artic=0.6,
            comp=[("block", "pizz", "twofour", 0.12, 60), ("pad", 0.3)], bass="oompah", bass_inst="pizz", perc="tick", drops=True),
    7: dict(mood="dreamy pad + flute, slow", key="Ab", bpm=66, prog=["I7", "IV7", "vi7", "IV7"], cad="V", final="I7",
            lead="flute", cells="calm", reverb=3.4, wet=0.75,
            comp=[("pad", 0.55), ("arp", "kalimba", "sparse", 0.08)], bass="whole", perc="none", breeze=0.025, birds=2),
    8: dict(mood="lo-fi guitar", key="D", mode="dorian", bpm=80, prog=["i9", "IV9", "VII7", "III7"], cad="IV", final="i9",
            lead="lofiguitar", cells="medium", swing=0.62, lofi=True,
            comp=[("block", "epiano", "lofi", 0.11, 60)], bass="lofi", perc="lofi"),
    9: dict(mood="cheeky woodwinds", key="G", mode="dorian", bpm=100, prog=["i", "IV", "i", "VII"], cad="IV", final="i",
            lead="clarinet", lead2="bassoon", lead_mode="alt2", cells="bouncy", artic=0.55,
            comp=[("block", "pizz", "twofour", 0.10, 60), ("pad", 0.2)], bass="oompah", bass_inst="upright", perc="tick"),
    10: dict(mood="sunny ukulele", key="Bb", bpm=112, prog=["I", "IV", "V", "IV"], cad="V", final="I",
             lead="ukulele", cells="bouncy",
             comp=[("strum", "ukulele", "island", 0.07, 64)], bass="folk", perc="soft", birds=3),
    11: dict(mood="romantic strings-lite", key="Db", bpm=72, prog=["vi", "IV", "I", "V"], cad="V", final="Ia9",
             lead="strings", cells="calm", reverb=3.0,
             comp=[("arp", "harp", "harp", 0.10), ("counter", "cello")], bass="whole", perc="none"),
    12: dict(mood="comedic bassoon/marimba", key="F", bpm=104, prog=["I", "V7", "V7", "I", "IV", "I", "V7", "I"],
             cad="V", final="I", lead="bassoon", lead2="marimba", lead_mode="alt2", cells="bouncy", artic=0.5,
             comp=[("block", "marimba", "twofour", 0.10, 64)], bass="oompah", perc="tick"),
    13: dict(mood="airy ambient guitar", key="B", mode="dorian", bpm=74, prog=["i9", "IV", "i9", "III7"], cad="IV",
             final="i9", lead="ambguitar", cells="calm", reverb=3.8, wet=0.8,
             comp=[("pad", 0.45), ("arp", "guitar", "halfnotes", 0.09)], bass="whole", perc="none", breeze=0.03, birds=2),
    14: dict(mood="cheerful acoustic", key="E", bpm=108, prog=["I", "IV", "vi", "V"], cad="V", final="I",
             lead="guitar", lead2="glock", lead_mode="double", cells="medium",
             comp=[("strum", "guitar", "folk", 0.09, 48)], bass="halves", perc="pot", birds=3),
    15: dict(mood="the warmest track, a full arrangement", key="Bb", bpm=90,
             prog=["I", "V", "vi", "iii", "IV", "I", "IV", "V"], cad="V", final="Ia9",
             lead="flute", lead2="marimba", lead_mode="double", cells="medium",
             comp=[("arp", "guitar", "up8", 0.13), ("pad", 0.45), ("counter", "cello"), ("block", "piano", "whole", 0.07, 60)],
             bass="trailer", perc="full", birds=4, breeze=0.015),
    16: dict(mood="bright kalimba", key="D", bpm=110, prog=["I", "V", "IV", "I"], cad="V", final="Ia9",
             lead="kalimba", cells="bouncy",
             comp=[("arp", "guitar", "dotted", 0.10), ("pad", 0.3)], bass="syncop", perc="shaker", birds=3),
    17: dict(mood="very soft, mostly game sound", key="C", bpm=68, prog=["I7", "IV9"], cad="IV9", final="I7",
             lead="piano", cells="calm", reverb=3.0, wet=0.7,
             comp=[("pad", 0.55)], bass="none", perc="none", breeze=0.03, birds=1),
    18: dict(mood="quirky clarinet", key="A", bpm=98, prog=["I", "ii", "iii", "ii"], cad="V", final="I",
             lead="clarinet", cells="bouncy", artic=0.7,
             comp=[("block", "marimba", "offbeat", 0.08, 62), ("pad", 0.2)], bass="oompah", bass_inst="upright",
             perc="tick", drops=True),
    19: dict(mood="autumnal folk guitar", key="E", mode="aeolian", bpm=88, prog=["i", "VI", "III", "VII"], cad="VII",
             final="ia9", lead="guitar", lead2="lowflute", lead_mode="alt2", cells="medium",
             comp=[("arp", "guitar", "travis", 0.13), ("pad", 0.35)], bass="folk", perc="pot", breeze=0.03),
    20: dict(mood="playful glockenspiel", key="G", bpm=112, prog=["IV", "V", "I", "vi"], cad="V", final="I",
             lead="glock", cells="bouncy",
             comp=[("block", "pizz", "offbeat", 0.10, 60), ("pad", 0.35)], bass="pulse", bass_inst="pizz", perc="shaker"),
    21: dict(mood="gentle waltz", key="Eb", bpm=96, meter=3, prog=["I", "IV", "V", "I", "vi", "ii", "V", "I"],
             cad="V", final="I", lead="violin", cells="waltz",
             comp=[("arp", "harp", "waltz6", 0.10), ("pad", 0.3)], bass="waltz", perc="waltz"),
    22: dict(mood="café jazz-lite", key="Gb", bpm=92, prog=["ii7", "V7", "I7", "vi7"], cad="V7", final="I9",
             lead="vibes", cells="medium", swing=0.64,
             comp=[("block", "epiano", "jazz", 0.10, 60)], bass="walk", bass_inst="upright", perc="brush"),
    23: dict(mood="hopeful piano", key="B", bpm=76, prog=["IV", "I", "V", "vi"], cad="V", final="Ia9",
             lead="piano", cells="calm",
             comp=[("arp", "piano", "wave", 0.07), ("pad", 0.4), ("counter", "strings")], bass="whole", perc="none", birds=2),
    24: dict(mood="airy harp", key="E", bpm=80, prog=["I7", "ii7", "iii7", "IV7"], cad="V", final="I7",
             lead="harp", lead2="lowflute", lead_mode="alt2", cells="calm", reverb=3.2,
             comp=[("arp", "harp", "harp", 0.08), ("pad", 0.45)], bass="whole", perc="none", breeze=0.025, birds=3),
    25: dict(mood="tiny music box", key="Ab", bpm=78, meter=3, prog=["I", "IV", "I", "V"], cad="V", final="I",
             lead="musicbox", cells="waltz",
             comp=[("arp", "musicbox", "waltz3", 0.08, 70), ("pad", 0.4)], bass="waltz", perc="none"),
    26: dict(mood="warm, light", key="Db", bpm=90, prog=["I", "IV9", "iii7", "vi"], cad="V", final="Ia9",
             lead="epiano", lead2="ocarina", lead_mode="alt2", cells="medium",
             comp=[("strum", "guitar", "half", 0.08, 47), ("pad", 0.35)], bass="halves", perc="soft", birds=3),
    27: dict(mood="bright acoustic", key="C", bpm=118, prog=["I", "V", "ii", "IV"], cad="V", final="I",
             lead="mandolin", cells="bouncy",
             comp=[("strum", "guitar", "folk", 0.08, 48)], bass="pulse", perc="pot", birds=4),
    28: dict(mood="celebratory but soft", key="G", bpm=100, prog=["IV", "V", "iii", "vi", "ii", "V", "I", "I"],
             cad="V", final="Ia9", lead="flute", lead2="glock", lead_mode="double", cells="medium",
             comp=[("arp", "marimba", "up8", 0.09), ("pad", 0.4)], bass="syncop", perc="full", birds=5, drops=True),
    29: dict(mood="the finale theme", key="F", bpm=92, prog=["I", "iii", "IV", "V"], cad="V", final="Ia9",
             override={10: "IV"}, lead="strings", lead2="marimba", lead_mode="double", cells="medium", fixed="theme",
             comp=[("arp", "harp", "up8", 0.09), ("pad", 0.4), ("counter", "cello"), ("strum", "guitar", "half", 0.06, 41)],
             bass="trailer", perc="pot", birds=6, breeze=0.02),
    30: dict(mood="a new arrangement of day 1's mood (warm acoustic, medium tempo)", key="D", bpm=98,
             prog=["I", "IV", "I", "V", "vi", "IV", "ii", "V"], cad="V", final="I",
             lead="guitar", lead2="kalimba", lead_mode="alt2", cells="medium",
             comp=[("strum", "guitar", "folk", 0.08, 50), ("pad", 0.35)], bass="folk", perc="shaker", birds=4, breeze=0.02),
    31: dict(mood="warm, inviting explainer (the generic reel)", key="A", bpm=100, length=46.0,
             prog=["I", "IV", "I", "V", "vi", "IV", "ii", "V"], cad="V", final="Ia9",
             lead="flute", lead2="glock", lead_mode="alt2", cells="medium",
             comp=[("strum", "guitar", "folk", 0.09, 48), ("pad", 0.35)], bass="folk", perc="shaker", birds=3, breeze=0.015),
}

# the trailer's celebration theme (compose.py bars 21-24) and the outro motif, for day 29
THEME = [
    [(0, .5, 84), (.5, .5, 81), (1, .5, 77), (1.5, .5, 81), (2, 1.5, 84), (3.5, .5, 81)],
    [(0, .5, 79), (.5, .5, 81), (1, 1, 84), (2, .5, 81), (2.5, .5, 79), (3, 1, 76)],
    [(0, .5, 77), (.5, .5, 79), (1, .5, 81), (1.5, .5, 82), (2, 1.5, 86), (3.5, .5, 84)],
    [(0, 1, 84), (1, .5, 82), (1.5, .5, 81), (2, 2, 79)],
]
THEME_TAIL = [[(0, 1, 86), (1, 1, 84), (2, 2, 81)], [(0, 1, 79), (1, 1, 76), (2, 1, 79), (3, 1, 84)]]


# ---------------------------------------------------------------- render one track

def render(num):
    global rng, LENGTH, N
    S = TRACKS[num]
    LENGTH = float(S.get("length", 32.0))   # most tracks 32 s; a longer reel gets a longer track
    N = int(LENGTH * SR)
    rng = np.random.default_rng(1000 + num * 17)
    key = Key(S["key"], S.get("mode", "major"))
    meter = S.get("meter", 4)
    bpm = S["bpm"]
    beat = 60 / bpm
    barlen = meter * beat
    nb = int((LENGTH - 2.8) // barlen)  # bars before the final chord
    final_bar = nb + 1
    swing = S.get("swing", 0.5)
    mx = Mix()

    def T(b, bt=0.0):
        w = np.floor(bt)
        if abs(bt - w - 0.5) < 1e-6:
            bt = w + swing
        return (b - 1) * barlen + bt * beat

    def h(sd=0.005):
        return rng.normal(0, sd)

    def v(sd=0.08):
        return 1 + rng.normal(0, sd)

    prog = S["prog"]
    chords = {}
    for b in range(1, final_bar + 1):
        name = prog[0] if b == 1 else prog[(b - 2) % len(prog)]
        if b == nb:
            name = S.get("cad", "V")
        if b == final_bar:
            name = S["final"]
        name = S.get("override", {}).get(b, name)
        chords[b] = parse_chord(name)
    end_ring = LENGTH - T(final_bar)

    # ---- comp layers
    for layer in S["comp"]:
        kind = layer[0]
        if kind == "pad":
            gain = layer[1]
            segs = []
            for b in range(1, final_bar + 1):
                notes = voicing(key, chords[b], 60, n=4)
                if segs and segs[-1][0] == notes:
                    segs[-1][2] = T(b + 1) if b < final_bar else LENGTH
                else:
                    segs.append([notes, T(b), T(b + 1) if b < final_bar else LENGTH])
            for k, (notes, a, e) in enumerate(segs):
                last = k == len(segs) - 1
                pad(mx, notes, a, (e - a) if not last else end_ring - 1.0, gain, a=2.0 if k == 0 else 0.35,
                    rel=2.2 if last else 0.8, wet=0.5 + 0.3 * S.get("wet", 0.4))
        elif kind == "counter":
            fn, g0, rev, lo, hi, _ = INST[layer[1]]
            prev = None
            for b in range(1, final_bar + 1):
                pcs = chords[b]["pcs"]
                cands = [m for m in range(lo, hi - 4) if (key_idx(key, m) is not None and key_idx(key, m) % 7 in pcs)]
                if prev is None:
                    m = min(cands, key=lambda c: abs(c - (lo + 8)))
                else:
                    m = min(cands, key=lambda c: (abs(c - prev) if c != prev else 0.5))
                prev = m
                dur = barlen * 0.98 if b < final_bar else end_ring - 0.6
                mx.place(fn(hz(m), dur), T(b) + h(), g0 * 0.55, pan=-0.25, rev=rev)
        else:
            inst = layer[1]
            fn, g0, rev, lo, hi, _ = INST[inst]
            gain = layer[3]
            center = layer[4] if len(layer) > 4 else 62
            prev = None
            for b in range(1, final_bar + 1):
                ch = chords[b]
                if b == final_bar:  # one slow roll of the final chord
                    vo = voicing(key, ch, center + 2, n=4) if kind != "strum" else spread(key, ch, center, 6)
                    for i, m in enumerate(vo):
                        mx.place(fn(hz(m), end_ring - 0.5), T(b) + i * 0.05, gain * 0.9, pan=-0.3 + 0.12 * i, rev=rev + 0.1)
                    continue
                if kind == "arp":
                    vo = voicing(key, ch, center, n=4, prev=prev)
                    prev = vo
                    tones = vo + [x + 12 for x in vo]
                    for bt, iv in ARP[layer[2]]:
                        if bt >= meter:
                            continue
                        acc = 1.0 if bt == int(bt) else 0.75
                        mx.place(fn(hz(tones[iv % len(tones)]), beat * 1.3), T(b, bt) + h(), gain * acc * v(),
                                 pan=-0.3, rev=rev)
                elif kind == "strum":
                    n = 4 if inst == "ukulele" else 6
                    if inst == "ukulele":
                        tri = voicing(key, ch, center, n=3)
                        vo = sorted(tri + [tri[0] + 12])
                    else:
                        vo = spread(key, ch, center, n)
                    for bt, down, g in STRUM[layer[2]]:
                        if bt >= meter:
                            continue
                        order = vo if down else vo[::-1][: max(3, len(vo) - 2)]
                        for i, m in enumerate(order):
                            mx.place(fn(hz(m), beat * 0.9), T(b, bt) + i * 0.012 + h(0.003), gain * g * v(0.05),
                                     pan=-0.25 + 0.06 * i, rev=rev)
                elif kind == "block":
                    vo = voicing(key, ch, center, n=4 if len(ch["tones"]) > 3 else 3, prev=prev)
                    prev = vo
                    for bt, du in BLOCK[layer[2]]:
                        if bt >= meter:
                            continue
                        for i, m in enumerate(vo):
                            mx.place(fn(hz(m), du * beat), T(b, bt) + i * 0.008 + h(0.003), gain * v(0.05),
                                     pan=0.2, rev=rev)

    # ---- bass
    bstyle = S.get("bass", "whole")
    bfn = {"upright": upright, "pizz": pizz, "round": bass}[S.get("bass_inst", "round")]
    bgain = {"upright": 0.6, "pizz": 0.55, "round": 0.42}[S.get("bass_inst", "round")]
    if bstyle != "none":
        for b in range(1, final_bar + 1):
            r = chords[b]["root"]
            if b == final_bar:
                mx.place(bfn(hz(bass_midi(key, r)), end_ring - 0.5), T(b), bgain)
                continue
            if b == 1 and bstyle not in ("whole", "waltz"):
                pat = [(0, meter - 0.2, 0)]
            elif bstyle == "walk":
                nr = chords[b + 1]["root"]
                tgt = bass_midi(key, nr)
                base = bass_midi(key, r)
                approach = key.midi(key_idx(key, tgt) + 1)
                pat_m = [base, key.midi(key_idx(key, base) + 2), key.midi(key_idx(key, base) + 4), approach]
                for i, m in enumerate(pat_m):
                    while m > 55:
                        m -= 12
                    mx.place(bfn(hz(m), beat * 0.9), T(b, i) + h(0.004), bgain * (1 if i == 0 else 0.8) * v(0.05))
                continue
            else:
                pat = BASS[bstyle]
            for bt, du, off in pat:
                if bt >= meter:
                    continue
                m = bass_midi(key, r + off)
                mx.place(bfn(hz(m), du * beat), T(b, bt) + h(0.004), bgain * v(0.05))

    # ---- lead
    lead = S["lead"]
    lfn, lg, lrev, llo, lhi, _ = INST[lead]
    lo_i, hi_i = key.idx_range(llo, lhi)
    lead_bars = list(range(2, nb + 1))
    if S.get("fixed") == "theme":
        notes = []
        for i, b in enumerate(lead_bars):
            src = THEME[i % 4] if i < 8 else THEME_TAIL[(i - 8) % 2]
            notes += [(b, bt, du, ("m", m - 12)) for bt, du, m in src]
        notes.append((final_bar, 0, 4, ("m", 77 - 12)))
    else:
        notes = write_melody(key, chords, lead_bars, meter, S.get("cells", "medium"), lo_i, hi_i, final_bar)
    artic = S.get("artic", 0.92)
    mode = S.get("lead_mode", "single")
    l2 = S.get("lead2")
    for b, bt, du, x in notes:
        m = x[1] if isinstance(x, tuple) else key.midi(x)
        dur = du * beat * artic if b != final_bar else end_ring - 0.8
        who = lead
        if l2 and mode == "alt2" and b != final_bar and ((b - 2) // 2) % 2 == 1:
            who = l2
        fn, g, rev, lo, hi, _ = INST[who]
        mm = m
        while mm > hi:
            mm -= 12
        while mm < lo:
            mm += 12
        t0 = T(b, bt) + h(0.006)
        mx.place(fn(hz(mm), dur), t0, g * v(0.06), pan=0.15 if who == lead else -0.35, rev=rev)
        if l2 and mode == "double":
            fn2, g2, rev2, lo2, hi2, _ = INST[l2]
            m2 = m + 12
            while m2 > hi2:
                m2 -= 12
            while m2 < lo2:
                m2 += 12
            mx.place(fn2(hz(m2), dur), t0 + 0.004, g2 * 0.55 * v(0.06), pan=-0.4, rev=rev2)

    # ---- percussion (from bar 2, none on the final chord except one soft kick)
    pc = S.get("perc", "none")
    for b in range(2, nb + 1):
        if pc == "none":
            break
        if pc in ("shaker", "pot", "full", "lofi"):
            g = {"shaker": 0.07, "pot": 0.06, "full": 0.08, "lofi": 0.045}[pc]
            for s in range(meter * 2):
                acc = 1.0 if s % 2 else 0.55
                mx.place(shaker(), T(b, s * 0.5) + h(0.006), g * acc * v(0.15), pan=0.35, rev=0.1)
        if pc in ("pot", "full"):
            for bt in (1, 3):
                mx.place(pot(), T(b, bt) + h(0.003), (0.22 if pc == "pot" else 0.26) * v(), pan=0.1, rev=0.25)
            mx.place(kick(), T(b, 0), 0.35 if pc == "pot" else 0.55, rev=0.03)
            if pc == "full":
                mx.place(kick(), T(b, 2), 0.45, rev=0.03)
                for bt in (1, 3):
                    mx.place(snap(), T(b, bt) + h(0.003), 0.04 * v(), pan=0.1, rev=0.3)
        if pc == "soft":
            for bt in (0, 2):
                mx.place(kick(), T(b, bt), 0.38, rev=0.03)
            for bt in (1.5, 3.5):
                mx.place(shaker(), T(b, bt) + h(0.006), 0.05 * v(0.15), pan=0.35, rev=0.1)
        if pc == "lofi":
            for bt in (0, 2.5):
                mx.place(kick(), T(b, bt), 0.55, rev=0.03)
            for bt in (1, 3):
                mx.place(snap(), T(b, bt) + h(0.004), 0.08 * v(), pan=0.05, rev=0.2)
                mx.place(pot(520), T(b, bt) + h(0.004), 0.10 * v(), pan=0.05, rev=0.2)
        if pc == "tick":
            for bt in range(meter):
                mx.place(pot(1250 if bt % 2 == 0 else 1050), T(b, bt) + h(0.003), 0.09 * (1.0 if bt == 0 else 0.7) * v(),
                         pan=0.3, rev=0.15)
            mx.place(kick(), T(b, 0), 0.28, rev=0.03)
        if pc == "brush":
            for bt in range(meter):
                mx.place(brush(0.2 if bt % 2 else 0.12), T(b, bt) + h(0.004), (0.05 if bt % 2 else 0.035) * v(),
                         pan=0.25, rev=0.15)
            for bt in (1.5, 3.5):
                mx.place(brush(0.06), T(b, bt), 0.025, pan=0.25, rev=0.15)
            mx.place(kick(), T(b, 0), 0.25, rev=0.03)
        if pc == "waltz":
            mx.place(kick(), T(b, 0), 0.3, rev=0.03)
            for bt in (1, 2):
                mx.place(shaker(), T(b, bt) + h(0.005), 0.06 * v(0.15), pan=0.35, rev=0.1)
    if pc in ("pot", "full", "soft", "lofi"):
        mx.place(kick(), T(final_bar), 0.3, rev=0.05)

    # ---- texture: water drops (the tidy chain), birds, breeze
    if S.get("drops"):
        scale_up = [x for x in range(0, 9)]
        for b in range(3, nb, 4):
            for i, d in enumerate(scale_up[::2][:4]):
                mx.place(droplet(hz(key.midi(d + 7))), T(b, i * 0.5 + 2) if meter == 4 else T(b, i * 0.5),
                         0.06 + 0.01 * i, pan=0.4, rev=0.35)
    nbirds = S.get("birds", 0)
    for _ in range(nbirds):
        t = rng.uniform(1.0, 27.5)
        mx.place(bird(str(rng.choice(["tweet", "whistle", "tweet", "trill", "robin"]))), t,
                 rng.uniform(0.025, 0.045), pan=rng.uniform(-0.8, 0.8), rev=0.6)
    if S.get("breeze"):
        breeze(mx, 0, LENGTH, S["breeze"])

    # ---- mix
    mix = master(mx, S)
    return mix, dict(nb=nb, barlen=barlen)


def key_idx(key, m):
    for i in range(-40, 50):
        if key.midi(i) == m:
            return i
    return None


def master(mx, S):
    decay = S.get("reverb", 2.3)
    ir_t = tt(decay + 0.4)
    ir = np.zeros((2, len(ir_t)))
    lp = butter(1, 4500, fs=SR, output="sos")
    for ch in range(2):
        ir[ch] = sosfilt(lp, rng.normal(0, 1, len(ir_t))) * np.exp(-6.91 * ir_t / decay)
    ir = np.concatenate([np.zeros((2, int(0.02 * SR))), ir], axis=1)
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    mix = mx.dry.copy()
    wet_amt = 0.5 + 0.35 * S.get("wet", 0.4)
    for ch in range(2):
        mix[ch] += fftconvolve(mx.wet[ch], ir[ch])[:N] * wet_amt

    if S.get("lofi"):  # tape-ish: darker, a touch of saturation, vinyl crackle and hiss
        mix = sosfilt(butter(2, 3600, fs=SR, output="sos"), mix, axis=1)
        mix = np.tanh(mix * 1.5 / max(np.abs(mix).max(), 1e-9)) * np.abs(mix).max() / 1.5
        crackle = np.zeros(N)
        pos = rng.integers(0, N, int(LENGTH * 9))
        crackle[pos] = rng.normal(0, 1, len(pos)) * rng.uniform(0.2, 1, len(pos))
        crackle = sosfilt(butter(2, 1500, btype="high", fs=SR, output="sos"), crackle)
        hiss = sosfilt(butter(2, [800, 5000], btype="band", fs=SR, output="sos"), rng.normal(0, 1, N))
        lvl = np.sqrt((mix ** 2).mean())
        for ch in range(2):
            mix[ch] += (crackle * 0.35 + hiss * 0.05) * lvl

    mix = sosfilt(butter(2, 30, btype="high", fs=SR, output="sos"), mix, axis=1)
    t = np.arange(N) / SR
    env = np.clip(t / 0.5, 0, 1) ** 2
    f0 = LENGTH - 2.6
    env *= np.where(t > f0, np.cos(np.clip((t - f0) / (LENGTH - f0), 0, 1) * np.pi / 2) ** 2, 1.0)
    mix *= env
    return loudness(mix)


def loudness(mix):
    """Slow zero-phase compressor whose threshold is searched until the peak-normalised (-1 dBFS) track sits at
    TARGET_RMS_DB, plus the trailer's gentle tanh on the very top for the transients."""
    x = mix / np.abs(mix).max()
    a = np.abs(x).max(axis=0)
    slow = np.maximum(sosfiltfilt(butter(1, 5, fs=SR, output="sos"), a), 1e-6)
    fast = np.maximum(sosfiltfilt(butter(1, 40, fs=SR, output="sos"), a), 1e-6)

    def apply(thr, fthr=1.0):
        y = x * np.where(slow > thr, (thr / slow) ** (1 - 1 / 3.0), 1.0)
        y = y * np.where(fast > fthr, (fthr / fast) ** (1 - 1 / 2.5), 1.0)  # plucks: tame the attacks
        y = y / np.abs(y).max()
        y = np.tanh(y * 1.2) / np.tanh(1.2)
        return y * PEAK / np.abs(y).max()

    def rms_db(y):
        return 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-12)

    def search(f, lo, hi):
        lo, hi = np.log(lo), np.log(hi)
        for _ in range(20):
            m = 0.5 * (lo + hi)
            if rms_db(f(np.exp(m))) < TARGET_RMS_DB:
                hi = m
            else:
                lo = m
        return np.exp(lo)

    y = apply(1.0)
    if rms_db(y) >= TARGET_RMS_DB:  # already dense (pads): just turn it down, the peak lands a little under -1 dBFS
        return y * 10 ** ((TARGET_RMS_DB - rms_db(y)) / 20)
    SLOW_FLOOR = 0.12  # don't squash the phrasing more than this
    if rms_db(apply(SLOW_FLOOR)) >= TARGET_RMS_DB:
        return apply(search(apply, SLOW_FLOOR, 1.0))
    ft = search(lambda f: apply(SLOW_FLOOR, f), 0.01, 1.0)
    return apply(SLOW_FLOOR, ft)


def describe(num):
    S = TRACKS[num]
    mode = S.get("mode", "major")
    lead = INST[S["lead"]][5]
    if S.get("lead2"):
        lead += (" answered by " if S.get("lead_mode") == "alt2" else " doubled by ") + INST[S["lead2"]][5]
    return {"mood": S["mood"], "key": f"{S['key']} {mode}", "bpm": S["bpm"], "meter": f"{S.get('meter', 4)}/4",
            "lead": lead, "progression": " - ".join(S["prog"]) + f" (cadence {S.get('cad', 'V')} -> {S['final']})"}


def main():
    nums = [int(a) for a in sys.argv[1:]] or list(TRACKS)
    for num in nums:
        y, info = render(num)
        path = OUT / f"track_{num:02d}.wav"
        wavfile.write(path, SR, (np.clip(y, -1, 1).T * 32767).astype(np.int16))
        rms = 20 * np.log10(np.sqrt((y ** 2).mean()))
        print(f"track_{num:02d}  {describe(num)['key']:<12} {TRACKS[num]['bpm']:>3} bpm  {info['nb']:>2} bars  "
              f"RMS {rms:6.2f} dBFS  peak {20 * np.log10(np.abs(y).max()):5.2f} dBFS  {TRACKS[num]['mood']}", flush=True)
    (OUT / "tracks.json").write_text(json.dumps({f"{n:02d}": describe(n) for n in TRACKS}, indent=2, ensure_ascii=False),
                                     encoding="utf-8")


if __name__ == "__main__":
    main()
