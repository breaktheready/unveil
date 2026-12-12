import numpy as np, wave
SR = 48000; DUR = 37.5
t = np.arange(int(SR * DUR)) / SR
out = np.zeros_like(t)

def env(a, b, fade=1.6):
    return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)

chords = [
    (0.0, 10.6, [146.83, 185.00, 220.00, 277.18]),
    (9.0, 18.4, [123.47, 146.83, 185.00, 220.00]),
    (16.8, 25.8, [98.00, 146.83, 185.00, 246.94]),
    (24.2, 32.2, [110.00, 146.83, 164.81, 220.00]),
    (30.6, 39.0, [146.83, 185.00, 220.00, 329.63]),
]
for a, b, notes in chords:
    e = env(a, b)
    for f in notes:
        v = sum(np.sin(2 * np.pi * (f + d) * t) for d in (-0.5, 0.5)) / 2
        v += 0.18 * np.sin(2 * np.pi * 2 * f * t)
        out += 0.09 * e * v * (0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * t + f))

def bell(at, f, gain=0.10, decay=1.4):
    m = t >= at
    x = t[m] - at
    v = (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(2 * np.pi * 2.01 * f * x) + 0.08 * np.sin(2 * np.pi * 3 * f * x))
    out[m] += gain * v * np.exp(-x / decay) * np.clip(x / 0.004, 0, 1)

pent = [587.33, 659.25, 739.99, 880.00, 987.77]
rng = np.random.default_rng(3)
tt = 6.9
while tt < 30:
    bell(tt, pent[rng.integers(len(pent))], 0.045, 1.1)
    tt += 1.2 * rng.choice([1, 1, 2])
# the reveal and the title get a small rising chime
for i, f in enumerate([587.33, 739.99, 880.00, 1174.66]):
    bell(19.2 + i * 0.16, f, 0.08, 2.0)
for i, f in enumerate([587.33, 880.00, 1108.73, 1318.51]):
    bell(34.0 + i * 0.2, f, 0.07, 2.4)

# a little space: two feedback delays
y = out.copy()
for d, g in ((0.31, 0.32), (0.47, 0.24)):
    n = int(d * SR)
    for _ in range(4):
        y[n:] += g * y[:-n] * 0.6
out = y
fade = np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1)
out *= fade
out = out / np.max(np.abs(out)) * 0.45
pcm = (out * 32767).astype(np.int16)
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
