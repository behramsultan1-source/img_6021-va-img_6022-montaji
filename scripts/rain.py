"""Soft rain ambience only (for the no-music version). Usage: python3 rain.py out.wav [seconds]"""
import numpy as np, wave, sys
SR = 44100; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 18.8; N = int(SR * DUR); t = np.arange(N) / SR
def pink(n, seed):
    w = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); f = np.arange(len(w)); f[0] = 1
    return np.fft.irfft(w / np.sqrt(f), n)
ch = []
for s in (11, 12):
    r = pink(N, s); r /= np.abs(r).max()
    d = np.zeros(N); g = np.random.default_rng(s + 5)
    for i in g.integers(0, N - 400, 1400):
        d[i:i + 300] += g.standard_normal(300) * np.exp(-np.arange(300) / 30) * g.uniform(.05, .3)
    ch.append(r * 0.6 + d * 0.5)
m = np.stack(ch, 1); m /= np.abs(m).max()
fade = np.minimum(np.clip(t / 1.0, 0, 1), np.clip((DUR - t) / 1.5, 0, 1))
m = m * fade[:, None] * 0.35
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes())
