# Seamless 8 s rain loop (filtered noise + random drips), 44.1 kHz mono -> S_Rain.wav
import numpy as np, wave
SR, T = 44100, 8.0
n = int(SR * T)
rng = np.random.default_rng(3)
white = rng.standard_normal(n)
# pink-ish: sum of smoothed noises
spec = np.fft.rfft(white)
f = np.fft.rfftfreq(n, 1 / SR)
shape = 1 / np.maximum(f, 40) ** 0.6
shape *= np.exp(-((f - 3500) / 6000) ** 2) * 0.7 + 0.3
shape[f > 12000] *= np.exp(-(f[f > 12000] - 12000) / 3000)
hiss = np.fft.irfft(spec * shape, n)   # circular -> loops seamlessly
hiss /= np.abs(hiss).max()
drips = np.zeros(n)
for t in rng.integers(0, n, 900):
    L = int(SR * rng.uniform(0.004, 0.012))
    env = np.exp(-np.linspace(0, 6, L))
    tone = np.sin(2 * np.pi * rng.uniform(1800, 5200) * np.arange(L) / SR)
    idx = (t + np.arange(L)) % n
    drips[idx] += env * tone * rng.uniform(0.05, 0.25)
sig = 0.55 * hiss + drips
sig /= np.abs(sig).max() * 1.15
data = (sig * 32767).astype(np.int16)
with wave.open('S_Rain.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())
print('ok', n)
