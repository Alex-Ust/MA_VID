"""Text and formulas -> alpha masks, rendered with matplotlib's built-in
Computer Modern mathtext (no LaTeX installation needed)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

_cache = {}

def T(s):
    """Plain text -> mathtext roman string."""
    s = s.replace("\\", "").replace(" ", r"\ ")
    for a, b in [("→", r"}\rightarrow\mathrm{"), ("·", r"}\cdot\mathrm{"), ("–", "{-}"),
                 ("−", "{-}"), ("×", r"{\times}"), (",", "{,}"), ("%", r"\%"), ("#", r"\#")]:
        s = s.replace(a, b)
    return r"$\mathrm{" + s + "}$"

def alpha_mask(s, size):
    """Return a 2-D uint8 alpha mask of string s (mathtext) at font size `size` px-ish."""
    key = (s, round(size, 2))
    if key in _cache:
        return _cache[key]
    dpi = 100
    fig = Figure(figsize=(40, 4), dpi=dpi)
    canvas = FigureCanvasAgg(fig)
    fig.patch.set_alpha(0)
    fig.text(0.02, 0.5, s, fontsize=size * 72 / dpi, color="white", va="center", ha="left",
             math_fontfamily="cm")
    canvas.draw()
    a = np.asarray(canvas.buffer_rgba())[:, :, 3]
    ys, xs = np.nonzero(a > 0)
    if len(xs) == 0:
        m = np.zeros((2, 2), np.uint8)
    else:
        m = np.ascontiguousarray(a[max(ys.min() - 2, 0):ys.max() + 3, max(xs.min() - 2, 0):xs.max() + 3])
    _cache[key] = m
    return m

MONO = "DejaVu Sans Mono"
_adv = {}
def mono_advance(size):
    """Width of one character cell of the code font, in pixels (measured from matplotlib itself)."""
    key = round(size, 2)
    if key not in _adv:
        fig = Figure(figsize=(30, 2), dpi=100)
        canvas = FigureCanvasAgg(fig)
        tx = fig.text(0.01, 0.5, "M" * 100, fontsize=size * 72 / 100, family=MONO)
        _adv[key] = tx.get_window_extent(canvas.get_renderer()).width / 100.0
    return _adv[key]

def mono_mask(s, size):
    """Code text: fixed-height mask, character i starts at x = 2 + i * mono_advance(size)."""
    key = ("mono", s, round(size, 2))
    if key in _cache:
        return _cache[key]
    dpi = 100
    cw = mono_advance(size)
    wpx = int(np.ceil(len(s) * cw)) + 6
    hpx = int(np.ceil(size * 1.5))
    fig = Figure(figsize=((wpx + 20) / dpi, (hpx + 20) / dpi), dpi=dpi)
    canvas = FigureCanvasAgg(fig)
    fig.patch.set_alpha(0)
    base = 10 + int(size * 0.38)                       # baseline, pixels from the bottom
    fig.text(12 / (wpx + 20), base / (hpx + 20), s.replace("$", r"\$"), fontsize=size * 72 / dpi, color="white",
             va="baseline", ha="left", family=MONO)
    canvas.draw()
    a = np.asarray(canvas.buffer_rgba())[:, :, 3]
    m = np.ascontiguousarray(a[10:10 + hpx, 10:10 + wpx])
    _cache[key] = m
    return m
