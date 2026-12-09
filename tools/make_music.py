"""Render the original background loop "Clock Wise - Race Against the Clock".

A time-themed board-game cue: tick-tock woodblocks keep the clock running,
a marimba ostinato gives the playful "your move" energy, plucked bass and a
soft heartbeat add light tension, a celesta motif carries the mystery of time
travel, and a deep clock bell strikes at the top of each section.

Pure numpy/scipy synthesis (no samples). Output is a seamless loop.
Usage: python3 make_music.py out.wav
"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
BPM = 108
BEAT = 60 / BPM
BAR = 4 * BEAT
BARS = 32
L = int(round(BARS * BAR * SR))
TAIL = int(5 * SR)
rng = np.random.default_rng(1209)
out = np.zeros((L + TAIL, 2))


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def add(sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= len(out):
        return
    n = min(len(sig), len(out) - i)
    out[i:i + n, 0] += sig[:n] * np.cos((pan + 1) * np.pi / 4) * gain
    out[i:i + n, 1] += sig[:n] * np.sin((pan + 1) * np.pi / 4) * gain


def tt(d):
    return np.arange(int(d * SR)) / SR


# --- instruments -------------------------------------------------------------
def woodblock(f, d=0.09):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 70) + 0.4 * np.sin(2 * np.pi * f * 1.52 * t) * np.exp(-t * 110)
    click = rng.standard_normal(len(t)) * np.exp(-t * 600) * 0.3
    return s + click


def marimba(f, d=0.7):
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
         + 0.25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 18)
         + 0.08 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40))
    return s * np.minimum(1, t / 0.002)


def celesta(f, d=1.6):
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4)
         + 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)
         + 0.12 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 7))
    return s * np.minimum(1, t / 0.003)


def pluck(f, d=0.9):
    """Karplus-Strong plucked bass."""
    n = int(d * SR)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    buf = np.convolve(buf, [0.5, 0.5], 'same')
    y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    lp = butter(2, 900, 'lp', fs=SR, output='sos')
    return sosfilt(lp, y)


def kick(d=0.35):
    t = tt(d)
    f = 95 * np.exp(-t * 18) + 42
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def shaker(d=0.07):
    t = tt(d)
    hp = butter(3, 6000, 'hp', fs=SR, output='sos')
    return sosfilt(hp, rng.standard_normal(len(t))) * np.exp(-t * 60) * np.minimum(1, t / 0.008)


def clock_bell(f=midi(38), d=5.0):
    t = tt(d)
    parts = [(1, 1, .9), (2.0, .6, 1.4), (2.76, .45, 2.0), (4.07, .25, 3.0), (5.4, .15, 4.0)]
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in parts)
    return s * np.minimum(1, t / 0.004)


def pad(notes, d):
    t = tt(d)
    s = np.zeros(len(t))
    for n in notes:
        for det in (-.08, .08):
            fr = midi(n) * 2 ** (det / 12)
            for h in range(1, 6):
                s += np.sin(2 * np.pi * fr * h * t + rng.uniform(0, 6)) / h ** 1.8
    env = np.minimum(1, t / 0.9) * np.clip((d - t) / 1.2, 0, 1)
    return s * env


# --- harmony (2 bars per chord) ---------------------------------------------
# D minor "race against the clock": i - VI - VII - V | i - VI - iv - V | III - VII - i - VI | iv - VII - V - V
CH = [
    (50, [62, 65, 69]), (46, [62, 65, 70]), (48, [64, 67, 72]), (45, [61, 64, 69]),
    (50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69]),
    (41, [60, 65, 69]), (48, [64, 67, 72]), (50, [62, 65, 69]), (46, [62, 65, 70]),
    (43, [62, 67, 70]), (48, [64, 67, 72]), (45, [61, 64, 69]), (45, [61, 64, 67]),
]
PAT_A = [0, 2, 1, 2, 0, 2, 1, 2]
PAT_B = [0, 1, 2, 3, 2, 1, 0, 2]

for ci, (root, tones) in enumerate(CH):
    t0 = ci * 2 * BAR
    full = ci >= 2  # first 4 bars: lighter intro
    add(pad([root + 12] + tones, 2 * BAR + 1.2), t0, gain=0.010)
    ext = tones + [tones[0] + 12]
    for b in range(2):
        bt = t0 + b * BAR
        pat = PAT_A if (ci + b) % 2 == 0 else PAT_B
        for k, idx in enumerate(pat):
            note = ext[idx] + (12 if (ci % 4 == 3 and k >= 4) else 0)
            vel = 0.9 if k % 2 == 0 else 0.6
            add(marimba(midi(note)), bt + k * BEAT / 2, pan=0.25 if k % 2 else -0.15, gain=0.05 * vel)
        # plucked bass: 1, 3 and a pickup on the "and" of 4
        add(pluck(midi(root)), bt, gain=0.32)
        add(pluck(midi(root + 7 if b == 0 else root)), bt + 2 * BEAT, gain=0.26)
        if full and b == 1:
            add(pluck(midi(root + 12)), bt + 3.5 * BEAT, gain=0.18)

# tick-tock clock on every beat (the "time is running" pulse)
for beat in range(BARS * 4):
    t0 = beat * BEAT
    add(woodblock(1900 if beat % 2 == 0 else 1300), t0, pan=-.3 if beat % 2 == 0 else .3, gain=0.10)

# heartbeat kick + shaker once the game is "on"
for bar in range(4, BARS):
    for b in (0, 2):
        add(kick(), bar * BAR + b * BEAT, gain=0.32)
    add(kick(), bar * BAR + 2.5 * BEAT, gain=0.12)
    for e in range(8):
        add(shaker(), bar * BAR + e * BEAT / 2, pan=0.4, gain=0.05 if e % 2 else 0.025)

# deep clock bell at the top of each 16-bar section
for bar in (0, 16):
    add(clock_bell(), bar * BAR, gain=0.11)
    add(clock_bell(midi(45)), bar * BAR + 0.02, gain=0.05)

# celesta motif ("the mystery of time"), bars 9-16 and 25-32
MOTIF = [(0, 74, 1), (1, 77, 1), (2, 76, 1), (3, 72, 1), (4, 74, 2), (6, 69, 2),
         (8, 70, 1), (9, 72, 1), (10, 74, 1), (11, 77, 1), (12, 76, 3), (15, 73, 1),
         (16, 74, 1), (17, 77, 1), (18, 81, 1), (19, 79, 1), (20, 77, 2), (22, 76, 2),
         (24, 74, 1), (25, 72, 1), (26, 70, 1), (27, 69, 1), (28, 73, 2), (30, 76, 2)]
mel = np.zeros(len(out))
for start_bar in (8, 24):
    for beat, note, dur in MOTIF:
        s = celesta(midi(note), 1.6)
        i = int((start_bar * BAR + beat * BEAT) * SR)
        n = min(len(s), len(mel) - i)
        mel[i:i + n] += s[:n]
d = int(BEAT * 0.75 * SR)
ml, mr = mel.copy(), mel * 0.6
for k in range(1, 5):
    sh = np.zeros_like(mel)
    sh[k * d:] = mel[:-k * d] * 0.38 ** k
    (mr if k % 2 else ml)[:] += sh
out[:, 0] += ml * 0.05
out[:, 1] += mr * 0.05

# rising swell into the loop restart (last bar)
t = tt(BAR)
sw = sosfilt(butter(2, [2500, 8000], 'bp', fs=SR, output='sos'), rng.standard_normal(len(t))) * (t / BAR) ** 3
add(sw, (BARS - 1) * BAR, gain=0.05)

# room reverb
irn = int(2.2 * SR)
t = tt(2.2)
ir = rng.standard_normal((irn, 2)) * np.exp(-t * 3.0)[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(out[:, c], ir[:, c])[:len(out)] for c in range(2)], 1)
mix = out * 0.85 + wet * 0.30

loop = mix[:L].copy()
loop[:TAIL] += mix[L:L + TAIL]
loop = sosfilt(butter(2, 12000, 'lp', fs=SR, output='sos'), loop, axis=0)
loop = np.tanh(loop / np.abs(loop).max() * 1.2) / np.tanh(1.2) * 0.88
wavfile.write(sys.argv[1], SR, (loop * 32767).astype(np.int16))
print('seconds', round(L / SR, 2))
