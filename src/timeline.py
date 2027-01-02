"""All timings shared by the picture and the sound.

The video is a chain of parts. Every part is drawn by a scene function that has its own clock
("local time", seconds); the table below says which stretch of that clock is shown.
Video time of a part = sum of the lengths of the parts before it.
"""
import numpy as np

FPS = 30
S6_OUT = 235.5                               # scene 6 clock: the hand-over to the sliders starts here
# (part name, scene function, local start, local end)
PARTS = [("s0_title", "s0", 0, 6),
         ("s1_hook", "s1", 1.9, 30),
         ("s2_numbers", "s2", 30, 60),
         ("s3_tones", "s3", 60, 98),
         ("s4_fourier", "s4", 0, 159),
         ("phase", "phase", 0, 45),
         ("s5_spectrum", "s5", 145, 175),
         ("s6_equalizer", "s6", 175, S6_OUT),
         ("gibbs", "gibbs", 0, 60),
         ("s6_code", "s6code", 0, 30),
         ("s6_outro", "s6", S6_OUT, S6_OUT + 6),
         ("s7_sliders", "s7", 220, 240),
         ("hiss", "noise_scene", 0, 74),
         ("selective", "ai_scene", 0, 108)]

def part_start(name):
    """Video time at which a part begins."""
    v = 0.0
    for n, _, a, b in PARTS:
        if n == name:
            return v
        v += b - a
    raise KeyError(name)

def video_time(name, local):
    a = next(a for n, _, a, b in PARTS if n == name)
    return part_start(name) + local - a

def locate(v):
    """Video time -> (part name, scene function, local time)."""
    acc = 0.0
    for n, fn, a, b in PARTS:
        if v < acc + (b - a) - 1e-9:
            return n, fn, a + v - acc
        acc += b - a
    n, fn, a, b = PARTS[-1]
    return n, fn, b

TOTAL = sum(b - a for _, _, a, b in PARTS)
CLIP = 4.0                                   # length of each melody excerpt, seconds

# scene 1 clock: (start, signal, label)
HOOK = [(2.5, "x", "original"), (7.0, "nb", "version 1"), (11.5, "nm", "version 2"), (16.0, "nt", "version 3")]
# scene 3 clock: pure tones (start, frequency Hz, loudness) and their sum
TONES = [(61.5, 100, 0.50), (67.5, 1000, 0.25), (73.5, 5000, 0.12)]
TONE_LEN = 2.5
SUM_T = 80.0
# scene 5 clock: each band alone
BANDS5 = [(148.0, "b"), (156.0, "m"), (164.0, "t")]
# scene 6 clock: three demos. drop = the mask goes to 0, wave = the wave is rebuilt (inverse transform),
# play = sound starts, ret = the mask returns to 1
DEMOS = [dict(key="nb", label="No bass", drop=186.5, wave=200.0, play=204.0, ret=210.0),
         dict(key="nm", label="No midrange", drop=212.0, wave=214.0, play=216.0, ret=222.0),
         dict(key="nt", label="No treble", drop=224.0, wave=226.0, play=228.0, ret=234.0)]
# which step of the recipe is highlighted when: (from, to, step index)
STEPS = [(178.5, 185, 0), (185, 199, 1), (199, 211.3, 2), (212, 214, 1), (214, 223.3, 2), (224, 226, 1), (226, 235.3, 2)]
# scene 7 clock: sliders
SL0 = 220.5
GAIN_KEYS = [
    [(221.5, 1), (223.5, 2), (225.0, 2), (227.0, 0), (229.5, 0), (231.0, 1)],            # bass
    [(230.5, 1), (232.0, 0.15), (233.5, 0.15), (235.0, 1)],                              # midrange
    [(226.5, 1), (228.0, 0), (229.5, 0), (231.0, 1.6), (233.5, 1.6), (235.0, 1)],        # treble
]

def sm(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)

def ramp(t, a, b):
    return sm((t - a) / (b - a))

def pulse(t, a, b, d=0.6):
    """Fade in at a, fade out ending at b."""
    return ramp(t, a, a + d) * (1 - ramp(t, b - d, b))

def keys(t, kf):
    """Smooth keyframe interpolation; t may be an array."""
    t = np.asarray(t, float)
    out = np.full(t.shape, float(kf[0][1]))
    for (t0, v0), (t1, v1) in zip(kf[:-1], kf[1:]):
        m = t >= t0
        out[m] = v0 + (v1 - v0) * sm((t[m] - t0) / (t1 - t0))
    return out if out.shape else float(out)

def gains(t):
    return [keys(t, k) for k in GAIN_KEYS]
