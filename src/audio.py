"""Builds every sound used in the video and the final soundtrack."""
import numpy as np
from melody import melody, SR
import timeline as tl

F_LO, F_HI = 250.0, 4000.0          # bass | midrange | treble borders, Hz
XO_OCT = 1 / 3                      # width of the smooth crossover, octaves

def smooth_step(f, fc, width_oct=XO_OCT):
    """0 below fc, 1 above, with a smooth (raised-cosine) edge width_oct octaves wide."""
    f = np.maximum(np.asarray(f, float), 1e-6)
    z = np.clip(np.log2(f / fc) / width_oct + 0.5, 0, 1)
    return 0.5 - 0.5 * np.cos(np.pi * z)

def remove_bass(x, fs=SR):
    """The whole equalizer in five lines (these are the lines shown in the video)."""
    N = len(x)
    X = np.fft.rfft(x)                 # complex spectrum: N/2 + 1 numbers X[k]
    f = np.fft.rfftfreq(N, 1 / fs)     # frequency of each k in Hz: k * fs / N
    H = smooth_step(f, 250.0)          # real mask: 0 below 250 Hz, 1 above
    Y = H * X                          # scale every complex coefficient
    y = np.fft.irfft(Y, N)             # inverse transform: N real samples
    return y

def band_weights(f):
    """Three masks H(f) (bass, mid, treble) that add up to exactly 1."""
    a, b = smooth_step(f, F_LO), smooth_step(f, F_HI)
    return 1 - a, a - b, b

def split(x):
    """Same recipe for all three bands at once: FFT -> multiply by each mask -> inverse FFT."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return [np.fft.irfft(X * w, len(x)) for w in band_weights(f)]

def excerpt(x, dur=tl.CLIP, fade=0.15):
    y = x[:int(dur * SR)].copy()
    n = int(fade * SR); y[-n:] *= np.linspace(1, 0, n)
    return y

def tone(freq, dur=tl.TONE_LEN):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.3)
    return np.sin(2 * np.pi * freq * t) * env

_built = None
def build():
    global _built
    if _built is not None:
        return _built
    S = {}
    x = excerpt(melody(4))
    S["x"] = x
    S["b"], S["m"], S["t"] = split(x)
    S["nb"], S["nm"], S["nt"] = remove_bass(x), x - S["m"], x - S["t"]
    x8 = melody(8)
    b8, m8, t8 = split(x8)
    tt = tl.SL0 + np.arange(len(x8)) / SR
    gb, gm, gt = tl.gains(tt)
    S["sliders"] = 0.55 * (gb * b8 + gm * m8 + gt * t8)
    S["x8"] = x8
    _built = S
    return S

def treble_cut(t):
    return tl.ramp(t,4,4.6)*(1-tl.ramp(t,7,7.6))


def noisy_intro():
    from experiment import noise_track, hiss
    noise = noise_track()[:SR].copy()
    noise[:SR//10] *= np.linspace(0,1,SR//10)
    voice = hiss()[0]
    high = split(voice)[2]
    return np.r_[noise,voice-high*treble_cut(2+np.arange(len(voice))/SR)]


def soundtrack():
    S = build()
    out = np.zeros(int(round(tl.TOTAL * SR)))
    def put(sig, part, local, g=1.0):
        i = int(round(tl.video_time(part, local) * SR)); n = min(len(sig), len(out) - i)
        out[i:i + n] += g * sig[:n]
    for t0, key, _ in tl.HOOK: put(excerpt(S[key]), "s1_hook", t0, 0.8)
    for t0, f, g in tl.TONES: put(tone(f), "s3_tones", t0, g)
    put(sum(g * tone(f) for _, f, g in tl.TONES), "s3_tones", tl.SUM_T)
    put(tone(100, 2.4), "s4_fourier", 2, .4)
    for freq, gain, found in [(100, .4, 76.5), (250, .28, 82), (400, .2, 87.5)]:
        put(tone(freq, 2.6), "s4_fourier", 70, gain)
        put(tone(freq, 1.8), "s4_fourier", found, gain)
    for t0, key in tl.BANDS5: put(excerpt(S[key]), "s5_spectrum", t0, 0.8)
    for d in tl.DEMOS: put(excerpt(S[d["key"]]), "s6_equalizer", d["play"], 0.8)
    put(S["sliders"], "s7_sliders", tl.SL0, 1.2)
    from experiment import hiss, selective
    clip = excerpt(S["x"])
    put(clip, "phase", 2, .8)
    put(clip[::-1], "phase", 8, .8)
    out = np.tanh(out)                     # soft limiter for the boosted-bass moment
    put(noisy_intro(),'hiss',1)
    put(hiss()[0],'hiss',58)
    put(hiss()[1],'hiss',65)
    from experiment import estimated_tracks, PLAYBACK
    put(selective()[0],'selective',2)
    for i,enabled in enumerate(PLAYBACK):
        put(np.array(enabled) @ estimated_tracks(),'selective',80+7*i)
    return out

if __name__ == "__main__":
    import os
    from scipy.io import wavfile
    os.makedirs("../out", exist_ok=True)
    wavfile.write("../out/audio.wav", SR, (soundtrack() * 32767).astype(np.int16))
    print("wrote ../out/audio.wav")
