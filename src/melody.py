"""The demo melody: 128 BPM, kick + bass (low), lead + chords (mid), hi-hats (high)."""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
BPM = 128
S16 = 60 / BPM / 4          # one sixteenth note, seconds
BAR = 16 * S16              # 1.875 s

def melody(bars=4, tail=0.5):
    N = int(SR * BAR * bars) + int(SR * tail)
    out = np.zeros(N)
    rng = np.random.default_rng(1)

    def add(sig, t0, g=1.0):
        i = int(t0 * SR); n = min(len(sig), N - i)
        if n > 0: out[i:i + n] += g * sig[:n]

    def f(m): return 440 * 2 ** ((m - 69) / 12)

    def tone(freq, dur, harm, dec):
        t = np.arange(int(dur * SR)) / SR; y = np.zeros_like(t)
        for k, a in harm:
            if k * freq < 18000: y += a * np.sin(2 * np.pi * k * freq * t)
        env = np.exp(-t * dec) * np.minimum(1, t / 0.004) * np.minimum(1, (dur - t) / 0.01)
        return y * env

    def kick():
        t = np.arange(int(0.28 * SR)) / SR; fr = 45 + 90 * np.exp(-t * 28)
        return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 11)

    def hat(dur=0.05):
        n = rng.standard_normal(int(dur * SR)); sos = butter(4, 7000, 'hp', fs=SR, output='sos')
        t = np.arange(len(n)) / SR; return sosfilt(sos, n) * np.exp(-t * 70)

    def snare():
        n = rng.standard_normal(int(0.16 * SR)); sos = butter(2, [1200, 6000], 'bp', fs=SR, output='sos')
        t = np.arange(len(n)) / SR
        return (sosfilt(sos, n) * 0.8 + 0.5 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 24)

    sq = [(1, 1), (3, 1 / 3), (5, 1 / 5), (7, 1 / 7), (9, 1 / 9)]
    saw = [(k, 1 / k) for k in range(1, 7)]
    roots = [33, 29, 36, 31]                                   # A1 F1 C2 G1
    chords = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]
    lead = [[69, None, 72, None, 76, None, 81, None, 79, None, 76, None, 72, 76, None, None],
            [77, None, 72, None, 69, None, 72, None, 77, None, 81, None, 79, 77, None, None],
            [76, None, 72, None, 67, None, 72, None, 76, None, 79, None, 84, 79, None, None],
            [74, None, 71, None, 67, None, 71, None, 74, None, 79, None, 83, None, 86, None]]
    for bar in range(bars):
        b = bar % 4
        t0 = bar * BAR
        for q in range(4):
            add(kick(), t0 + q * 4 * S16, 0.7)
            add(hat(), t0 + (q * 4 + 2) * S16, 0.50)
            if q % 2 == 1: add(snare(), t0 + q * 4 * S16, 0.45)
        for i in range(16):
            if i % 4 != 0: add(hat(0.025), t0 + i * S16, 0.18)
            if i % 4 in (2, 3) or i % 8 == 1:
                add(tone(f(roots[b]), S16 * 0.95, saw, 9), t0 + i * S16, 0.30)
            m = lead[b][i]
            if m: add(tone(f(m), S16 * 1.9, sq, 7), t0 + i * S16, 0.32)
        for i in (0, 3, 6, 10, 12):
            for m in chords[b]: add(tone(f(m), S16 * 1.5, saw, 10), t0 + i * S16, 0.10)
    out = np.tanh(out * 1.1); out /= np.abs(out).max() / 0.95
    fade = np.linspace(1, 0, SR // 4); out[-len(fade):] *= fade
    return out

if __name__ == "__main__":
    from scipy.io import wavfile
    wavfile.write("melody.wav", SR, (melody() * 32767).astype(np.int16))
