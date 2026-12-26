"""Original calm Turkish-style (Hicaz makam) instrumental + rain ambience.
Ney-like flute, oud/kanun-like plucks (Karplus-Strong), drone, soft def drum."""
import numpy as np, wave, sys

SR = 44100
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
OUT = sys.argv[1]
N = int(SR * DUR)
rng = np.random.default_rng(7)
BPM = 66
B = 60 / BPM

def hz(midi, cents=0):
    return 440 * 2 ** ((midi - 69 + cents / 100) / 12)

# Hicaz on D4: D Eb(+koma) F# G A Bb C D
SCALE = {-3: (57, 0), -2: (58, 0), -1: (60, 0), 0: (62, 0), 1: (63, 15), 2: (66, -10), 3: (67, 0),
         4: (69, 0), 5: (70, 0), 6: (72, 0), 7: (74, 0), 8: (75, 15)}
def deg(d, octave=0):
    m, c = SCALE[d]
    return hz(m + 12 * octave, c)

L = np.zeros(N); R = np.zeros(N)
def add(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.cos((pan + 1) * np.pi / 4)
    R[i:i + len(sig)] += sig * np.sin((pan + 1) * np.pi / 4)

# ---------- drone (soft, swelling) ----------
t = np.arange(N) / SR
drone = np.zeros(N)
for f, a in [(hz(38), .5), (hz(45), .3), (hz(50), .18), (hz(57), .06)]:
    drone += a * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.11 * t))
swell = np.clip(t / 4, 0, 1) * (0.75 + 0.25 * np.sin(2 * np.pi * t / 9))
drone *= swell * 0.09
add(drone, 0, 0)

# ---------- ney (breathy flute) ----------
def ney(f, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * tt) * np.clip(tt / 0.5, 0, 1)
    ph = 2 * np.cumsum(np.pi * f * vib / SR)
    tone = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    noise = rng.standard_normal(n)
    # band-ish breath: smoothed noise modulated around pitch
    br = np.convolve(noise, np.ones(8) / 8, 'same') * 0.18 * np.sin(ph)
    env = np.minimum(np.clip(tt / 0.25, 0, 1), np.clip((dur - tt) / 0.45, 0, 1)) ** 1.3
    return (tone + br + 0.04 * noise) * env

# ---------- oud / kanun pluck ----------
def pluck(f, dur, bright=0.5):
    n = int(dur * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    buf = np.convolve(buf, np.ones(3) / 3, 'same') * (0.6 + bright)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    env = np.clip((dur - np.arange(n) / SR) / 0.08, 0, 1)
    return out * env

# melody: (beat, length_beats, degree, octave)
ney_line = [
    (2, 2, 4, 0), (4, 1, 3, 0), (5, 1, 2, 0), (6, 1.5, 1, 0), (7.5, .5, 2, 0), (8, 3, 0, 0),
    (12, 1.5, 2, 0), (13.5, .5, 3, 0), (14, 2, 4, 0), (16, 1, 5, 0), (17, 1, 4, 0),
    (18, 1, 3, 0), (19, 1, 2, 0), (20, 1.5, 1, 0), (21.5, .5, 2, 0), (22, 4, 0, 0),
]
for b, ln, d, o in ney_line:
    add(ney(deg(d, o), ln * B + 0.35), b * B, -0.15, 0.16)

oud_line = []
# gentle arpeggio ostinato on low strings, every half beat
arp = [0, 4, 2, 4, 0, 4, 3, 2]
for bar in range(7):
    for k, d in enumerate(arp):
        oud_line.append((bar * 4 + k * 0.5, d, -1, 0.35 if k % 2 else 0.55))
# answering phrases (kanun, higher) in the gaps
kanun = [(10, 4), (10.5, 5), (11, 4), (11.25, 5), (11.5, 3), (24, 7), (24.5, 6), (25, 5), (25.5, 4), (26, 2), (26.5, 1), (27, 0)]
for b, d, o, g in oud_line:
    add(pluck(deg(d, o), 1.6, 0.2), b * B, 0.25, 0.10 * g)
for b, d in kanun:
    add(pluck(deg(d, 1) / 2 * 2, 1.2, 0.6), b * B, 0.45, 0.07)

# ---------- def (frame drum), sofyan: DUM . te ke ----------
def drum(low=True):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    if low:
        f = 70 * (1 + 0.6 * np.exp(-tt * 30))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7)
    else:
        s = rng.standard_normal(n) * np.exp(-tt * 40)
        s = np.convolve(s, np.ones(4) / 4, 'same') + 0.4 * np.sin(2 * np.pi * 380 * tt) * np.exp(-tt * 25)
    return s
for bar in range(1, 7):
    b0 = bar * 4
    add(drum(True), b0 * B, -0.05, 0.20)
    add(drum(False), (b0 + 2) * B, 0.15, 0.035)
    add(drum(False), (b0 + 3) * B, 0.15, 0.03)
    add(drum(False), (b0 + 3.5) * B, 0.15, 0.022)

# ---------- reverb ----------
irn = int(2.2 * SR); it = np.arange(irn) / SR
def rev(x, seed):
    ir = np.random.default_rng(seed).standard_normal(irn) * np.exp(-it * 3.0)
    ir[0] = 0
    nfft = 1 << int(np.ceil(np.log2(len(x) + irn)))
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[: len(x)]
    return y / np.sqrt(np.sum(ir ** 2))
L = L + 0.32 * rev(L, 1); R = R + 0.32 * rev(R, 2)

# ---------- rain ambience ----------
def pink(n, seed):
    w = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    f = np.arange(len(w)); f[0] = 1
    return np.fft.irfft(w / np.sqrt(f), n)
for ch, s in ((0, 11), (1, 12)):
    rain = pink(N, s); rain /= np.abs(rain).max()
    drops = np.zeros(N)
    idx = np.random.default_rng(s + 5).integers(0, N - 2000, 900)
    for i in idx:
        drops[i:i + 300] += np.random.default_rng(i).standard_normal(300) * np.exp(-np.arange(300) / 40) * 0.25
    amb = (rain * 0.05 + drops * 0.04)
    if ch == 0: L += amb
    else: R += amb

# master: fades, normalize
fade = np.minimum(np.clip(t / 1.2, 0, 1), np.clip((DUR - t) / 2.5, 0, 1))
mix = np.stack([L, R], 1) * fade[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.2) / np.tanh(1.2) * 0.85
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', OUT, DUR)
