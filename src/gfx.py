"""Drawing helpers on top of cairo."""
import numpy as np
try:
    import cairo
except ImportError:                      # pip install cairocffi works too
    import cairocffi as cairo
from textimg import alpha_mask, mono_mask, mono_advance, T
from melody import SR

W, H = 1920, 1080
BG = (0.043, 0.051, 0.071)
WHITE = (0.94, 0.94, 0.91)
GREY = (0.56, 0.60, 0.66)
NEUTRAL = (0.74, 0.79, 0.86)
BASS = (0.345, 0.769, 0.867)
MID = (0.514, 0.80, 0.42)
TREB = (1.0, 0.82, 0.30)
RED = (0.988, 0.384, 0.333)
PURPLE = (0.74, 0.58, 0.97)
TEAL = (0.36, 0.84, 0.72)
ZONE_COL = [BASS, MID, TREB]

def lerp(a, b, u):
    return a + (b - a) * u

def mix(c1, c2, u):
    return tuple(lerp(a, b, u) for a, b in zip(c1, c2))

def new_surface():
    return cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)

def clear(ctx):
    ctx.set_source_rgb(*BG); ctx.paint()

# ---------------------------------------------------------------- text
_surf = {}
def _mask_surface(s, size, mono=False):
    key = (s, round(size, 2), mono)
    if key not in _surf:
        m = mono_mask(s, size) if mono else alpha_mask(s, size)
        h, w = m.shape
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
        buf = np.zeros((h, stride), np.uint8); buf[:, :w] = m
        surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_A8, w, h, stride)
        _surf[key] = (surf, buf, w, h)
    return _surf[key]

def text_size(s, size):
    _, _, w, h = _mask_surface(s, size)
    return w, h

def text(ctx, s, x, y, size, color=WHITE, alpha=1.0, anchor="c", scale=1.0, clip=None):
    """Draw mathtext string s centred vertically on y. anchor: c / l / r.
    clip=(u0,u1) shows only that horizontal fraction of the text."""
    if alpha <= 0.003:
        return
    surf, _, w, h = _mask_surface(s, size)
    ox = {"c": -w / 2, "l": 0, "r": -w}[anchor]
    ctx.save()
    ctx.translate(x, y); ctx.scale(scale, scale); ctx.translate(ox, -h / 2)
    if clip is not None:
        ctx.rectangle(clip[0] * w, 0, (clip[1] - clip[0]) * w, h); ctx.clip()
    ctx.set_source_rgba(*color, alpha)
    ctx.mask_surface(surf, 0, 0)
    ctx.restore()

def text_multi(ctx, parts, x, y, size, alpha=1.0):
    """One line of text whose pieces have different colours. parts = [(plain text, colour), ...]"""
    full = T("".join(p for p, _ in parts))
    w = text_size(full, size)[0]
    acc, u0 = "", 0.0
    for i, (p, col) in enumerate(parts):
        acc += p
        u1 = 1.0 if i == len(parts) - 1 else min(text_size(T(acc.rstrip() + "|"), size)[0] / w, 1.0)
        text(ctx, full, x, y, size, col, alpha, clip=(u0, u1))
        u0 = u1

def prefix_fractions(full, prefixes, size):
    """Where the given beginnings of a formula end, as fractions of the formula's width."""
    w = text_size(full, size)[0]
    return [min((text_size(p, size)[0] + 2) / w, 1.0) for p in prefixes]

def code(ctx, s, x, y, size, alpha=1.0, color=WHITE, spans=()):
    """One line of monospaced code starting at x. spans = [(first char, last char + 1, colour), ...]"""
    if alpha <= 0.003 or not s:
        return
    surf, _, w, h = _mask_surface(s, size, mono=True)
    cw = mono_advance(size)
    cuts = [(0, len(s), color)]
    for i0, i1, col in spans:
        nxt = []
        for a, b, c in cuts:
            if i1 <= a or i0 >= b:
                nxt.append((a, b, c)); continue
            if a < i0: nxt.append((a, i0, c))
            nxt.append((max(a, i0), min(b, i1), col))
            if i1 < b: nxt.append((i1, b, c))
        cuts = nxt
    for a, b, c in cuts:
        ctx.save()
        ctx.translate(x - 2, y - h / 2)
        ctx.rectangle(0 if a == 0 else 2 + a * cw, 0, (b - a) * cw + (2 if a == 0 else 0) + (2 if b == len(s) else 0), h)
        ctx.clip()
        ctx.set_source_rgba(*c, alpha); ctx.mask_surface(surf, 0, 0)
        ctx.restore()

# ---------------------------------------------------------------- curves
def polyline(ctx, xs, ys, color, alpha=1.0, lw=4.0, glow=True, close=False):
    if alpha <= 0.003 or len(xs) < 2:
        return
    ctx.new_path()
    ctx.move_to(xs[0], ys[0])
    for x, y in zip(xs[1:], ys[1:]):
        ctx.line_to(x, y)
    if close:
        ctx.close_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if glow:
        ctx.set_source_rgba(*color, 0.13 * alpha); ctx.set_line_width(lw * 3.2); ctx.stroke_preserve()
    ctx.set_source_rgba(*color, alpha); ctx.set_line_width(lw); ctx.stroke()

def line(ctx, x0, y0, x1, y1, color, alpha=1.0, lw=2.0):
    if alpha <= 0.003:
        return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*color, alpha); ctx.set_line_width(lw)
    ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()

def dot(ctx, x, y, r, color, alpha=1.0):
    if alpha <= 0.003:
        return
    ctx.set_source_rgba(*color, alpha); ctx.arc(x, y, r, 0, 2 * np.pi); ctx.fill()

def rect(ctx, x0, y0, x1, y1, color, alpha=1.0):
    if alpha <= 0.003:
        return
    ctx.set_source_rgba(*color, alpha); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()

# ---------------------------------------------------------------- waveforms
def envelope(sig, t0, t1, n):
    idx = np.clip(np.linspace(t0 * SR, t1 * SR, n + 1).astype(int), 0, len(sig) - 1)
    return np.minimum.reduceat(sig, idx[:-1]), np.maximum.reduceat(sig, idx[:-1])

def samples(sig, i0, i1):
    """sig[i0:i1] with zero padding outside."""
    out = np.zeros(i1 - i0)
    a, b = max(i0, 0), min(i1, len(sig))
    if b > a:
        out[a - i0:b - i0] = sig[a:b]
    return out

def draw_wave(ctx, sig, t0, t1, x0, x1, cy, amp, color=WHITE, alpha=1.0, lw=3.5, bright_to=None, dim=0.3):
    """Waveform of sig between times t0..t1 in the box x0..x1, centre cy, +-amp px for +-1.
    bright_to: x position of the play head; the part to its right is drawn dimmed."""
    if alpha <= 0.003:
        return
    spp = (t1 - t0) * SR / (x1 - x0)
    ctx.save()
    ctx.rectangle(x0 - 2, 0, x1 - x0 + 4, H); ctx.clip()
    def body(a):
        if spp > 8:
            n = int(x1 - x0)
            mn, mx = envelope(sig, t0, t1, n)
            xs = x0 + (np.arange(n) + 0.5) * (x1 - x0) / n
            ctx.new_path(); ctx.move_to(xs[0], cy - amp * mx[0])
            for x, v in zip(xs[1:], mx[1:]): ctx.line_to(x, cy - amp * v)
            for x, v in zip(xs[::-1], mn[::-1]): ctx.line_to(x, cy - amp * v)
            ctx.close_path()
            ctx.set_source_rgba(*color, a); ctx.fill_preserve()
            ctx.set_line_width(min(lw, 2.0)); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        else:
            i0 = int(np.floor(t0 * SR)) - 1; i1 = int(np.ceil(t1 * SR)) + 2
            v = samples(sig, i0, i1)
            xs = x0 + (np.arange(i0, i1) / SR - t0) / (t1 - t0) * (x1 - x0)
            polyline(ctx, xs, cy - amp * v, color, a, lw, glow=spp < 2)
    if bright_to is None:
        body(alpha)
    else:
        ctx.save(); ctx.rectangle(x0 - 2, 0, bright_to - x0 + 2, H); ctx.clip(); body(alpha); ctx.restore()
        ctx.save(); ctx.rectangle(bright_to, 0, x1 - bright_to + 2, H); ctx.clip(); body(alpha * dim); ctx.restore()
    ctx.restore()

# ---------------------------------------------------------------- spectrum bars
NB = 60
F_MIN, F_MAX = 20.0, 20000.0
EDGES = F_MIN * (F_MAX / F_MIN) ** (np.arange(NB + 1) / NB)
CENTERS = np.sqrt(EDGES[:-1] * EDGES[1:])
NFFT = 8192
_win = np.hanning(NFFT)
_freqs = np.fft.rfftfreq(NFFT, 1 / SR)
_binlo = np.searchsorted(_freqs, EDGES[:-1]); _binhi = np.searchsorted(_freqs, EDGES[1:])

def band_mags(sig, t):
    """Magnitude in each of the NB log-spaced bands around time t (short-time Fourier transform)."""
    i = int(t * SR) - NFFT // 2
    seg = samples(sig, i, i + NFFT) * _win
    mag = np.abs(np.fft.rfft(seg)) * 2 / _win.sum()
    out = np.interp(CENTERS, _freqs, mag)
    for k in range(NB):
        if _binhi[k] > _binlo[k]:
            out[k] = mag[_binlo[k]:_binhi[k]].max()
    return out

DB_RANGE = 48.0
def to_level(mag, ref):
    db = 20 * np.log10(np.maximum(mag, 1e-9) / ref)
    return np.clip(1 + db / DB_RANGE, 0, 1)

def fx(f, x0, x1):
    """Frequency -> x on the logarithmic axis."""
    return x0 + (np.log10(np.asarray(f, float) / F_MIN) / np.log10(F_MAX / F_MIN)) * (x1 - x0)

def draw_bars(ctx, levels, x0, x1, base, height, colors, alpha=1.0, gap=0.22):
    al = np.asarray(alpha, float) if np.ndim(alpha) else np.full(NB, float(alpha))
    if al.max() <= 0.003:
        return
    bw = (x1 - x0) / NB
    for k in range(NB):
        h = levels[k] * height
        if h < 0.5 or al[k] <= 0.003:
            continue
        c = colors[k] if isinstance(colors, list) else colors
        ctx.set_source_rgba(*c, al[k])
        ctx.rectangle(x0 + (k + gap / 2) * bw, base - h, bw * (1 - gap), h); ctx.fill()

def freq_axis(ctx, x0, x1, base, alpha=1.0, size=26):
    line(ctx, x0, base, x1, base, GREY, alpha, 2)
    for f, lab in [(20, "20"), (50, "50"), (100, "100"), (250, "250"), (1000, "1k"), (4000, "4k"), (10000, "10k"), (20000, "20k")]:
        x = fx(f, x0, x1)
        line(ctx, x, base, x, base + 8, GREY, alpha, 2)
        text(ctx, T(lab), x, base + 30, size, GREY, alpha)
