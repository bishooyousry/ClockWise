"""Render the original ambient loop "Clockwise - Between Ticks" for the Clock Wise game.

Pure numpy/scipy synthesis (no samples). Output: seamless 16-bar loop.
Usage: python3 make_music.py out.wav
"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
BPM = 75
BEAT = 60 / BPM
BARS = 16
L = int(round(BARS * 4 * BEAT * SR))
TAIL = int(6 * SR)
rng = np.random.default_rng(20261209)

out = np.zeros((L + TAIL, 2))


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def add(sig, start_s, pan=0.0, gain=1.0):
    i = int(start_s * SR)
    n = min(len(sig), len(out) - i)
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    out[i:i + n, 0] += sig[:n] * l * gain
    out[i:i + n, 1] += sig[:n] * r * gain


# chord roots + voicings (D minor journey: past -> present -> future)
chords = [
    [50, 57, 62, 65],  # Dm
    [46, 53, 58, 62],  # Bb
    [53, 57, 60, 65],  # F
    [48, 55, 60, 64],  # C
    [50, 57, 62, 65],  # Dm
    [43, 55, 58, 62],  # Gm
    [46, 53, 58, 65],  # Bb(add)
    [45, 57, 61, 64],  # A
]
CH_LEN = 2 * 4 * BEAT  # two bars each


def pad_voice(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for det in (-0.12, 0.0, 0.11):
        f = freq * 2 ** (det / 12)
        ph = rng.uniform(0, 2 * np.pi)
        for h in range(1, 9):
            s += np.sin(2 * np.pi * f * h * t + ph * h) / (h ** 1.6)
    att, rel = 1.6, 2.4
    env = np.minimum(1, t / att) * np.clip((dur - t) / rel, 0, 1)
    lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * t + rng.uniform(0, 6))
    return s * env * lfo


for ci, ch in enumerate(chords):
    st = ci * CH_LEN
    for k, note in enumerate(ch):
        v = pad_voice(midi(note), CH_LEN + 2.2)
        add(v, st, pan=(k - 1.5) * 0.35, gain=0.028)
    # sub bass pulse
    root = midi(ch[0] - 12)
    for b in range(8):
        if b % 2 == 0:
            n = int(BEAT * 1.8 * SR)
            t = np.arange(n) / SR
            env = (1 - np.exp(-t * 40)) * np.exp(-t * 1.6)
            add(np.sin(2 * np.pi * root * t) * env, st + b * BEAT, gain=0.16)

# clock ticks (tick / tock)
for b in range(BARS * 4):
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = butter(4, 2500 if b % 2 == 0 else 1600, 'hp', fs=SR, output='sos')
    click = sosfilt(hp, noise) * np.exp(-t * 140)
    tone = np.sin(2 * np.pi * (2100 if b % 2 == 0 else 1500) * t) * np.exp(-t * 90)
    add(click * 0.5 + tone * 0.3, b * BEAT, pan=-0.25 if b % 2 == 0 else 0.25, gain=0.09)

# bell arpeggio (pentatonic), sparse, enters after 4 bars
scale = [62, 65, 67, 69, 72, 74, 77, 79, 81]
bell = np.zeros(len(out))
for step in range(BARS * 8):
    bar = step // 8
    if bar < 2:
        continue
    if rng.random() > (0.42 if bar < 8 else 0.55):
        continue
    note = scale[rng.integers(0, len(scale))]
    f = midi(note)
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
         + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5)
         + 0.12 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 9))
    s *= np.minimum(1, t / 0.004)
    i = int(step * BEAT / 2 * SR)
    m = min(n, len(bell) - i)
    bell[i:i + m] += s[:m]

# ping-pong dotted-eighth delay on the bell
d = int(BEAT * 0.75 * SR)
bl = bell.copy()
br = np.zeros_like(bell)
fb = 0.45
src = bell.copy()
for k in range(1, 7):
    shifted = np.zeros_like(bell)
    shifted[k * d:] = src[:-k * d] * (fb ** k)
    if k % 2:
        br += shifted
    else:
        bl += shifted
out[:, 0] += bl * 0.05
out[:, 1] += br * 0.05 + bell * 0.03

# airy shimmer swells every 4 bars (filtered noise)
for s4 in range(0, BARS, 4):
    dur = 4 * 4 * BEAT
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal((n, 2))
    bp = butter(2, [3000, 7000], 'bp', fs=SR, output='sos')
    nf = sosfilt(bp, noise, axis=0)
    env = np.sin(np.pi * t / dur) ** 2
    i = int(s4 * 4 * BEAT * SR)
    out[i:i + n] += nf * env[:, None] * 0.012

# reverb (exponential noise impulse)
irn = int(3.2 * SR)
t = np.arange(irn) / SR
ir = rng.standard_normal((irn, 2)) * np.exp(-t * 2.1)[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(out[:, c], ir[:, c])[:len(out)] for c in range(2)], 1)
mix = out * 0.75 + wet * 0.55

# wrap tail to make a seamless loop
loop = mix[:L].copy()
loop[:TAIL] += mix[L:L + TAIL]

# gentle lowpass + normalise
lp = butter(2, 9000, 'lp', fs=SR, output='sos')
loop = sosfilt(lp, loop, axis=0)
loop /= np.abs(loop).max() / 0.85
wavfile.write(sys.argv[1], SR, (loop * 32767).astype(np.int16))
print('seconds', L / SR)
