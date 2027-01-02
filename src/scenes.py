"""The seven scenes. Every function draws the frame for global time t (seconds)."""
import numpy as np
import audio
import timeline as tl
from timeline import ramp, pulse, keys, sm
from gfx import *
from gfx import cairo

S = audio.build()
X = S["x"]
EX = {k: audio.excerpt(S[k]) for k in ("x", "nb", "nm", "nt", "b", "m", "t")}
BAND = [S["b"], S["m"], S["t"]]

# ---- spectrum data
_mags = np.array([band_mags(X, tt) for tt in np.arange(0.1, 3.9, 0.05)])
STATIC_MAG = np.sqrt((_mags ** 2).mean(0))
REF = STATIC_MAG.max() * 2.2
STATIC = to_level(STATIC_MAG, REF)
ZONES = [(20.0, audio.F_LO), (audio.F_LO, audio.F_HI), (audio.F_HI, 20000.0)]
ZONE_OF = np.digitize(CENTERS, [audio.F_LO, audio.F_HI])
BAR_W = np.array(audio.band_weights(CENTERS))          # mask value of each band at each bar
ZNAME = ["Bass", "Midrange", "Treble"]
ZRANGE = ["20–250 Hz", "250 Hz–4 kHz", "4–20 kHz"]
ZWHAT = ["kick, bass line", "melody, chords", "hi hats"]

def live(sig, t, ref=REF):
    return to_level(band_mags(sig, t), ref)

# ---- scene 2: the 20 samples we zoom into
NS = 20
def _pick():
    best, bi = -1, 0
    for i in range(int(0.3 * SR), int(3.5 * SR), 7):
        v = X[i:i + NS]
        if np.abs(v).max() < 0.85:
            sc = v.std() - 1.6 * np.abs(np.diff(v)).mean() - 0.5 * abs(v.mean())
            if sc > best: best, bi = sc, i
    return bi
N0 = _pick()
TF0, TF1 = (N0 - 0.5) / SR, (N0 + NS - 0.5) / SR
TC = (TF0 + TF1) / 2
WF = TF1 - TF0
TA = TC - 0.01                                           # start of the 20 ms window
UU = np.linspace(0, 1, 1200)
def _mel(u):                                             # melody inside the 20 ms window
    return np.interp(TA * SR + u * 0.02 * SR, np.arange(len(X)), X)
MEL = _mel(UU)

# ---- scene 4: winding, centre of mass, discrete frequencies
TM = 0.08                                                # length of the demo signal, seconds
TAU = UU * TM
PURE = np.cos(2 * np.pi * 100 * TAU)
MIXSIG = (np.sin(2 * np.pi * 100 * TAU) + 0.7 * np.sin(2 * np.pi * 250 * TAU) + 0.5 * np.sin(2 * np.pi * 400 * TAU)) / 2.0
FGRID = np.linspace(0, 500, 1001)
def com(sig, f):
    """Centre of mass of the wound-up signal = average of sig * e^(-2 pi i f t)."""
    return np.mean(sig[:-1] * np.exp(-2j * np.pi * f * TAU[:-1]))
COM_PURE = np.array([com(PURE, f) for f in FGRID])
COM_MIX = np.array([com(MIXSIG, f) for f in FGRID])
# winding frequency over time (scene 4 clock)
FK4 = [(14, 50), (17, 50), (21, 80), (23, 80), (27, 100), (33, 100), (36, 130), (37.5, 130), (39, 20), (46, 200),
       (48, 200), (50, 25), (53.5, 100), (55.5, 100), (59, 250), (61, 250), (64.5, 400), (66.5, 400), (69, 500),
       (70, 500), (72, 250), (73, 250), (76, 87.5), (79, 87.5), (80, 100), (83, 100), (84, 112.5), (86.5, 112.5),
       (88, 100)]
CX, CY, CR = 470, 703, 202
FORMULA = r"$X_k=\sum_{n=0}^{N-1}x_n\,e^{-2\pi i kn/N}$"
DOTF = r"$\mathrm{red\ dot}=\frac{1}{N}\sum_{n=0}^{N-1}x_n\,e^{-2\pi i kn/N}$"
_P1 = r"$\mathrm{red\ dot}=$"
_P2 = r"$\mathrm{red\ dot}=\frac{1}{N}\sum_{n=0}^{N-1}$"
_P3 = r"$\mathrm{red\ dot}=\frac{1}{N}\sum_{n=0}^{N-1}x_n$"
FSIZE = 78
_b1, _b2, _b3 = prefix_fractions(DOTF, [_P1, _P2, _P3], FSIZE)
# (clip from, clip to, colour, appear time, caption, caption y)
DOT_PARTS = [(_b2, _b3, WHITE, 93.0, "the samples", 42),
             (_b3, 1.0, PURPLE, 95.0, "position of the hand", 330),
             (_b1, _b2, RED, 97.0, "average of N points", 330),
             (0.0, _b1, RED, 99.0, "", 0)]
_bx = prefix_fractions(FORMULA, [r"$X_k$"], FSIZE)[0]

# ---- layouts (x0, x1, base, height)
SP_BIG = (160, 1760, 880, 500)
SP_SMALL = (160, 1760, 520, 310)
SP_SCORE = (1040, 1820, 865, 325)

ZX = [float(fx(np.sqrt(a * b), SP_BIG[0], SP_BIG[1])) for a, b in ZONES]

def lerp4(a, b, u):
    return tuple(lerp(p, q, u) for p, q in zip(a, b))

# =============================================================== shared pieces
def draw_zones(ctx, sp, r, alpha=0.10):
    x0, x1, base, hh = sp
    for k, (lo, hi) in enumerate(ZONES):
        rect(ctx, fx(lo, x0, x1), base - hh - 20, fx(hi, x0, x1), base, ZONE_COL[k], alpha * r[k])

def bar_colors(r):
    return [mix(NEUTRAL, ZONE_COL[z], r[z]) for z in ZONE_OF]

def draw_mask(ctx, g, sp, unit, alpha=1.0, yoff=0.0, lw=5):
    if alpha <= 0.003:
        return
    x0, x1, base, hh = sp
    f = F_MIN * (F_MAX / F_MIN) ** np.linspace(0, 1, 500)
    w = audio.band_weights(f)
    Hf = g[0] * w[0] + g[1] * w[1] + g[2] * w[2]
    xs = fx(f, x0, x1); ys = base - Hf * unit * hh + yoff
    for k, (lo, hi) in enumerate(ZONES):
        m = (f >= lo * 0.999) & (f <= hi * 1.001)
        polyline(ctx, xs[m], ys[m], ZONE_COL[k], alpha, lw)

def draw_sliders(ctx, g, alpha):
    if alpha <= 0.003:
        return
    ytop, ybot = 650, 960
    for k in range(3):
        x = ZX[k]; y = ybot - g[k] / 2 * (ybot - ytop)
        line(ctx, x, ytop, x, ybot, GREY, 0.45 * alpha, 8)
        for gv in (0, 1, 2):
            yy = ybot - gv / 2 * (ybot - ytop)
            line(ctx, x - 16, yy, x + 16, yy, GREY, 0.6 * alpha, 2)
            text(ctx, T("×%d" % gv), x - 34, yy, 24, GREY, 0.8 * alpha, "r")
        line(ctx, x, y, x, ybot, ZONE_COL[k], alpha, 8)
        dot(ctx, x, y, 34, ZONE_COL[k], 0.16 * alpha)
        dot(ctx, x, y, 21, ZONE_COL[k], alpha)
        dot(ctx, x, y, 8, BG, alpha)
        text(ctx, T("×%.1f" % g[k]), x + 46, y, 34, WHITE, alpha, "l")

def spectrum_panel(ctx, sp, bright, colors, bar_alpha=1.0, ghost=0.0, zones=None, axis=1.0, axis_size=26):
    x0, x1, base, hh = sp
    if zones is not None:
        draw_zones(ctx, sp, zones)
    if ghost > 0:
        draw_bars(ctx, STATIC, x0, x1, base, hh, colors, ghost)
    draw_bars(ctx, bright, x0, x1, base, hh, colors, bar_alpha)
    freq_axis(ctx, x0, x1, base, axis, axis_size)

# =============================================================== scene 0: title
def s0(ctx, t):
    a = pulse(t, 0.3, 5.8, 0.9)
    text(ctx, T("The Audio Equalizer"), 960, 400, 110, WHITE, a)
    text_multi(ctx, [("bass  ", BASS), ("·  ", GREY), ("midrange  ", MID), ("·  ", GREY), ("treble", TREB)],
               960, 535, 56, a)
    text(ctx, T("Aleksandr Ustinov,  Matvei Ludzskii"), 960, 730, 48, WHITE, pulse(t, 1.0, 5.8, 0.9))

# =============================================================== scene 1
SHOW = tl.HOOK + [(27.45, "x", "original")]
def s1(ctx, t):
    mv = ramp(t, 28, 30)
    cy, amp = lerp(400, 540, mv), lerp(150, 220, mv)
    x0, x1 = 110, 1810
    pa = ramp(t, 2.0, 2.6)
    out = 1 - ramp(t, 27, 28)
    playing = None
    for i, (t0, key, label) in enumerate(SHOW):
        ai = 1.0 if i == 0 else ramp(t, t0 - 0.45, t0 - 0.05)
        if i + 1 < len(SHOW):
            ai *= 1 - ramp(t, SHOW[i + 1][0] - 0.45, SHOW[i + 1][0] - 0.05)
        if ai <= 0.003:
            continue
        last = i == len(SHOW) - 1
        p = 1.0 if last else float(np.clip((t - t0) / tl.CLIP, 0, 1))
        bt = None if p >= 1 else x0 + p * (x1 - x0)
        draw_wave(ctx, S[key], 0, tl.CLIP, x0, x1, cy, amp, WHITE, 0.95 * ai * pa, bright_to=bt)
        if 0 < p < 1:
            line(ctx, bt, cy - amp - 10, bt, cy + amp + 10, WHITE, 0.9 * ai, 3)
            playing = (key, t - t0)
        text(ctx, T(label), x0, cy - amp - 45, 40, GREY, ai * pa * out, "l")
    ba = pa * out
    bx0, bx1, bb, bh = 110, 1810, 965, 300
    draw_bars(ctx, STATIC, bx0, bx1, bb, bh, NEUTRAL, 0.16 * ba)
    if playing:
        draw_bars(ctx, live(EX[playing[0]], playing[1]), bx0, bx1, bb, bh, NEUTRAL, ba)
    line(ctx, bx0, bb, bx1, bb, GREY, 0.7 * ba, 2)
    text(ctx, T("Same recording."), 960, 105, 72, WHITE, pulse(t, 6.6, 20.6))
    text(ctx, T("What did I remove?"), 960, 95, 72, WHITE, pulse(t, 20.9, 27.6))
    text(ctx, T("And how did I do it?"), 960, 185, 58, TEAL, pulse(t, 23.6, 27.6))

# =============================================================== scene 2
def s2_window(t):
    if t < 45:
        z = ramp(t, 30, 35)
        w = 4.0 * (WF / 4.0) ** z
        u = lerp(TC / 4.0, 0.5, z)
        return TC - u * w, TC - u * w + w
    z = ramp(t, 51.5, 56)
    w = WF * (0.02 / WF) ** z
    return TC - w / 2, TC + w / 2

def s2(ctx, t):
    x0, x1, cy, amp = 110, 1810, 540, 220
    t0, t1 = s2_window(t)
    if t < 45:
        line_a = (1 - 0.7 * ramp(t, 35, 36.2)) * (1 - ramp(t, 40, 41))
        ax_a = ramp(t, 30.5, 32) * (1 - ramp(t, 40, 41))
    else:
        line_a = max(0.3 * ramp(t, 48.6, 49.6), ramp(t, 50, 51.5))
        ax_a = ramp(t, 48.6, 49.6) * (1 - ramp(t, 56, 58))
    dots_a = ramp(t, 35, 36.2) * (1 - ramp(t, 40, 41)) + ramp(t, 48.6, 49.6) * (1 - ramp(t, 50.3, 51.5))
    line(ctx, x0, cy, x1, cy, GREY, 0.6 * ax_a, 2)
    lab = pulse(t, 31, 40.6) + pulse(t, 49, 56.5)
    text(ctx, T("air pressure"), x0, 275, 34, GREY, lab, "l")
    text(ctx, T("time →"), x1, 815, 34, GREY, lab, "r")
    if t < 56:
        draw_wave(ctx, X, t0, t1, x0, x1, cy, amp, WHITE, line_a)
    else:
        m = ramp(t, 56, 59.5)
        ys = lerp(amp * MEL, 170 * np.sin(2 * np.pi * 100 * 0.02 * UU), m)
        polyline(ctx, x0 + UU * (x1 - x0), cy - ys, mix(WHITE, BASS, m), 1.0, lerp(3.5, 5, m))
    # the samples
    idx = np.arange(N0, N0 + NS)
    vals = X[idx]
    xs = x0 + (idx / SR - t0) / (t1 - t0) * (x1 - x0)
    ys = cy - amp * vals
    if dots_a > 0.003:
        for x, y in zip(xs, ys):
            line(ctx, x, cy, x, y, TEAL, 0.55 * dots_a, 2.5)
            dot(ctx, x, y, 10, TEAL, dots_a)
    mv = ramp(t, 40, 42) - ramp(t, 48, 49.6)
    va_out = 1 - ramp(t, 50, 51)
    for i in range(NS):
        va = ramp(t, 37 + i * 0.07, 37.35 + i * 0.07) * va_out
        if va <= 0.003:
            continue
        s = ("%.2f" % vals[i]).replace("-", "−")
        px, py = xs[i], ys[i] + (-40 if vals[i] >= 0 else 40)
        rx, ry = 215 + i * (1470 / (NS - 1)), 540
        text(ctx, T(s), lerp(px, rx, mv), lerp(py, ry, mv), 27, mix(TEAL, WHITE, mv), va)
    br = ramp(t, 41.5, 42.3) * (1 - ramp(t, 47.6, 48.2))
    text(ctx, T("["), 135, 538, 96, GREY, br)
    text(ctx, T("]"), 1818, 538, 96, GREY, br)
    text(ctx, r"$\cdots$", 1765, 540, 30, GREY, br)
    text(ctx, T("Sound is just a list of numbers"), 960, 150, 76, WHITE, pulse(t, 38.5, 47.8))
    text(ctx, T("44,100 numbers every second"), 960, 700, 58, TEAL, pulse(t, 43.5, 47.8))

# =============================================================== scene 3
ROWY = [300, 520, 740]
TCOL = [BASS, MID, TREB]
TLAB = ["100 Hz", "1,000 Hz", "5,000 Hz"]
TDESC = ["low pitch", "medium pitch", "high pitch"]
SCROLL = 60 / (1340 / 0.02)                    # seconds of signal per second of video

def s3(ctx, t):
    x0 = 110
    merge = ramp(t, 78, 80)
    x1 = lerp(lerp(1810, 1450, ramp(t, 60, 61.5)), 1810, ramp(t, 80.5, 82))
    common = float(np.clip(t - tl.SUM_T, 0, tl.TONE_LEN)) * SCROLL
    rows_a = 1 - ramp(t, 79, 80.5)
    lab_out = 1 - ramp(t, 78, 79)
    parts = []
    for i, (tt, f, _) in enumerate(tl.TONES):
        sh = float(np.clip(t - tt, 0, tl.TONE_LEN)) * SCROLL + common
        sig = np.sin(2 * np.pi * f * (0.02 * UU + sh))
        parts.append(sig)
        if i == 0:
            mv = ramp(t, 60, 61.5)
            cy, amp, frac, app = lerp(540, ROWY[0], mv), lerp(170, 80, mv), 1.0, 1.0
            lab_a = ramp(t, 61.2, 61.8)
        else:
            a0 = tt - 0.9
            cy, amp, frac, app = ROWY[i], 80, ramp(t, a0, a0 + 0.8), ramp(t, a0, a0 + 0.2)
            lab_a = ramp(t, a0 + 0.3, a0 + 0.9)
        cy = lerp(cy, 540, merge)
        on = 0 < t - tt < tl.TONE_LEN
        n = max(int(frac * len(UU)), 2)
        polyline(ctx, x0 + UU[:n] * (x1 - x0), cy - amp * sig[:n], TCOL[i],
                 app * rows_a * (1.0 if on else 0.8), 5 if i == 0 else 3.5 if i == 1 else 2.2)
        text(ctx, T(TLAB[i]), 1500, cy - 24, 52, TCOL[i], lab_a * lab_out, "l")
        text(ctx, T(TDESC[i]), 1500, cy + 30, 36, GREY, lab_a * lab_out, "l")
    sum_a = ramp(t, 79, 80.5)
    if sum_a > 0.003:
        m = ramp(t, 84, 88)
        ys = lerp(80 * (parts[0] + parts[1] + parts[2]), 220 * MEL, m)
        polyline(ctx, x0 + UU * (x1 - x0), 540 - ys, WHITE, sum_a, 3.5)
    text(ctx, T("A pure tone = one frequency"), 960, 110, 70, WHITE, pulse(t, 61, 77.6))
    text(ctx, T("Add them up → a more complex wave"), 960, 110, 70, WHITE, pulse(t, 78.2, 84.2))
    text(ctx, T("Thousands of pure tones, each with its own loudness → any sound"), 960, 110, 54, WHITE,
         pulse(t, 84.6, 91.6))
    text(ctx, T("Can we unmix it?"), 960, 110, 70, WHITE, pulse(t, 92.2, 97.6))

# =============================================================== scene 4
def block(ctx, lines, x, alpha):
    """A few left-aligned lines of text: (y, size, colour, string)."""
    for y, size, col, string in lines:
        text(ctx, T(string), x, y, size, col, alpha, "l")

def explain_clock(ctx, t):
    """Fold one period of the time axis, then transfer signed samples."""
    title = ("What repeats every 10 milliseconds?" if t < 7 else
             "Join the ends of one 10 ms interval" if t < 14 else
             "Time sets the direction. Height sets the length." if t < 30 else
             "Where do the arrows point on average?")
    text(ctx,T(title),960,78,53,WHITE)
    x = 170 + 1580*UU
    y = 273 - 87*np.cos(4*np.pi*UU)
    line(ctx,170,273,1750,273,GREY,.6)
    polyline(ctx,x,y,WHITE,1,4)
    for j in range(5):
        xx = 170+395*j
        line(ctx,xx,177,xx,390,GREY,.45)
        text(ctx,T(f"{5*j} ms"),xx,411,30,PURPLE)
    if t<14:
        for j in range(3):
            dot(ctx,170+790*j,186,10,TEAL,ramp(t,1,2))
        text(ctx,T("100 cycles per second  →  1 cycle every 10 ms"),960,542,42,WHITE,pulse(t,1,7))
        text(ctx,T("Give 0, 10 and 20 ms the same position."),960,680,43,TEAL,pulse(t,3,7))
        text(ctx,T("Like 12, 24 and 36 hours on a clock."),960,773,36,GREY,pulse(t,4,7))
    if t<7:
        return
    # Bend a ruler of fixed arc length. Its midpoint finishes at nine o'clock.
    b = ramp(t,9,13)
    u = np.linspace(-.5,.5,241)
    h = -np.pi*b/2
    arc = 2*np.pi*max(b,1e-6)
    r = lerp(790,2*np.pi*CR,b)/arc
    xx = lerp(565,CX-CR,b)+r*(np.sin(h+arc*u)-np.sin(h))
    yy = lerp(500,CY,b)+r*(np.cos(h)-np.cos(h+arc*u))
    polyline(ctx,xx,yy,PURPLE,1,4)
    for j in range(0,241,60):
        dot(ctx,xx[j],yy[j],10 if j in (0,240) else 6,TEAL if j in (0,240) else PURPLE)
    if t<14:
        block(ctx,[(575,40,PURPLE,"One turn takes 10 ms."),
                   (662,38,TEAL,"The ends meet."),
                   (742,36,WHITE,"Every new cycle starts here.")],1010,ramp(t,7,8))
    for label,tx,ty in [('0, 10 ms',CX+CR+94,CY),('2.5 ms',CX,CY+CR+38),
                        ('5 ms',CX-CR-72,CY),('7.5 ms',CX,CY-CR-36)]:
        text(ctx,T(label),tx,ty,29,PURPLE,ramp(t,12.7,13.4))
    if t<14:
        return
    # Each stop shows the same instant on the waveform and the clock.
    ms = np.interp(t,[14,17,19,21,23,26,29,30,35],[0,0,2.5,2.5,5,5,10,10,20])
    a = 2*np.pi*ms/10
    v = np.cos(a)
    hx,hy = np.cos(a),np.sin(a)
    sx = 170+79*ms
    line(ctx,sx,165,sx,371,PURPLE,.7,3)
    line(ctx,sx,273,sx,273-87*v,TEAL,1,7)
    dot(ctx,sx,273-87*v,11,TEAL)
    trace = np.linspace(0,a,400)
    polyline(ctx,CX+CR*np.cos(trace)**2,CY+CR*np.sin(trace)*np.cos(trace),WHITE,.86,3)
    line(ctx,CX,CY,CX+CR*hx,CY+CR*hy,PURPLE,1,5)
    dot(ctx,CX+CR*hx,CY+CR*hy,10,PURPLE)
    line(ctx,CX,CY,CX+CR*v*hx,CY+CR*v*hy,TEAL,1,6)
    dot(ctx,CX+CR*v*hx,CY+CR*v*hy,12,TEAL)
    dot(ctx,CX,CY,5,WHITE)
    if t<30:
        desc = (("0 ms   →   right","Height +1   →   full length","The green point is on the rim.") if t<18 else
                ("2.5 ms   →   down","Height 0   →   zero length","The green point is at the centre.") if t<22 else
                ("5 ms   →   left","Height −1   →   reverse","The green point goes right again.") if t<27 else
                ("10 ms   →   right again","Height +1   →   full length","The next peak lands on the first."))
        block(ctx,[(565,40,PURPLE,desc[0]),(678,40,TEAL,desc[1]),(795,37,WHITE,desc[2])],
              980,max(pulse(t,start,end,.35) for start,end in [(14,17.4),(18.7,21.5),(22.7,26.5),(28.6,30)]))
    else:
        for angle in np.linspace(0,np.pi,16,endpoint=False):
            dot(ctx,CX+CR*np.cos(angle)**2,CY+CR*np.sin(angle)*np.cos(angle),6,WHITE,ramp(t,30,31))
        dot(ctx,CX+CR/2,CY,13,RED,ramp(t,31,32))
        block(ctx,[(565,38,WHITE,"White dots = samples on the clock"),
                   (679,39,RED,"Red dot = their average position"),
                   (793,37,WHITE,"The whole pattern leans right.")],945,ramp(t,30,31))


def s4(ctx, elapsed):
    if elapsed < 35:
        explain_clock(ctx, elapsed)
        return
    t = float(np.interp(elapsed,
        [35, 40, 44, 56, 60, 70, 94, 114, 134, 144, 159],
        [16, 17, 27, 33, 37, 47, 71, 91, 101, 106, 119]))
    x0, x1 = 110, 1810
    sig = lerp(PURE, MIXSIG, ramp(t, 46, 50))
    f = float(keys(t, FK4))
    # ---- the signal on top
    m1 = ramp(t, 0, 3)
    cy = lerp(540, 335, m1)
    ystrip = cy - lerp(220 * MEL, 100 * sig, m1)
    xstrip = x0 + UU * (x1 - x0)
    strip_a = 1 - ramp(t, 70.5, 72)
    polyline(ctx, xstrip, ystrip, WHITE, strip_a, 3.5)
    text(ctx, T("Start with one pure tone: 100 Hz"), 960, 190, 38, GREY, pulse(t, 2.5, 46))
    text(ctx, T("Now a mix of three tones:  100 Hz + 250 Hz + 400 Hz"), 960, 190, 38, GREY, pulse(t, 46.5, 70.5))
    text(ctx, T("Watch the average as we change the speed"), 960, 95, 56, WHITE, pulse(t, 14.8, 24.6))
    text(ctx, T("At 100 turns per second, the peaks line up"), 960, 95, 54, WHITE,
         pulse(t, 25, 36.6))
    text(ctx, T("Each frequency gets a score"), 960, 95, 66, WHITE, pulse(t, 37.5, 69.5))
    # ---- the circle
    ca = ramp(t, 2.5, 4) * (1 - ramp(t, 112, 113.5))
    c = com(sig, f)
    if ca > 0.003:
        ctx.set_source_rgba(*PURPLE, 0.45 * ca); ctx.set_line_width(2.5)
        ctx.arc(CX, CY, CR, 0, 2 * np.pi); ctx.stroke()
        line(ctx, CX - CR - 25, CY, CX + CR + 25, CY, GREY, 0.3 * ca, 1.5)
        line(ctx, CX, CY - CR - 25, CX, CY + CR + 25, GREY, 0.3 * ca, 1.5)
        ang = 2 * np.pi * f * TAU
        px = CX + CR * sig * np.cos(ang)
        py = CY + CR * sig * np.sin(ang)
        polyline(ctx, px, py, WHITE, ca, 3, glow=False)
        da = ramp(t, 15, 16) * ca
        dx, dy = CX + CR * c.real, CY - CR * c.imag
        line(ctx, CX, CY, dx, dy, RED, da, 3)
        dot(ctx, dx, dy, 22, RED, 0.2 * da); dot(ctx, dx, dy, 11, RED, da)
        la = ca * ramp(t, 4, 5)
        text(ctx, T("winding frequency:"), 440, 462, 32, PURPLE, la, "r")
        text(ctx, T("%s Hz" % ("%.1f" % f).rstrip("0").rstrip(".")), 456, 462, 32, PURPLE, la, "l")
        text(ctx, T("%.1f turns" % (f * TM)), 470, 938, 27, PURPLE,
             ca * ramp(t, 74.5, 75.5))
    # ---- explanations on the right
    block(ctx, [(600, 40, RED, "Red dot = the average position"),
                (658, 40, RED, "of all points (centre of mass)."),
                (760, 40, WHITE, "At 50 Hz, successive peaks land"),
                (818, 40, WHITE, "on opposite sides and balance.")], 1020, pulse(t, 15, 24.4))
    block(ctx, [(600, 40, WHITE, "One peak every 10 ms."),
                (680, 40, WHITE, "One full turn every 10 ms."),
                (738, 40, WHITE, "The peaks land together,"),
                (820, 40, RED, "so the red dot moves away.")], 1020, pulse(t, 26.5, 36.4))
    # Mark consecutive peaks on both plots using the same sample indices.
    pair = pulse(elapsed,35,40) + pulse(elapsed,44,56)
    if pair > 0:
        for j in (3,4):
            k = int(np.argmin(abs(TAU-j/100)))
            dot(ctx,xstrip[k],ystrip[k],11,TEAL,pair)
            dot(ctx,px[k],py[k],11,TEAL,pair)
        text(ctx,T("10 ms"),xstrip[0]+(x1-x0)*3.5/8,327,32,TEAL,pair)
    # ---- score plot, later the spectrum
    tr = ramp(t, 112.5, 115.5)
    px0, px1, pb, ph = lerp4(SP_SCORE, SP_BIG, tr)
    pa = ramp(t, 37, 39)
    lin_a = pa * (1 - ramp(t, 112.5, 113.5))
    kst = ramp(t, 74, 75) * (1 - ramp(t, 111, 112))            # the discrete (k) view
    sc = lerp(0.6, 0.3, ramp(t, 46, 50))
    line(ctx, px0, pb, px1, pb, GREY, pa, 2)
    for fv in range(0, 501, 100):
        xx = px0 + fv / 500 * (px1 - px0)
        line(ctx, xx, pb, xx, pb + 8, GREY, lin_a, 2)
        text(ctx, T(str(fv)), xx, pb + 30, 26, GREY, lin_a)
        text(ctx, T("k = %d" % round(fv * TM)), xx, pb + 72, 26, PURPLE, kst)
    text(ctx, T("winding frequency (Hz)"), (px0 + px1) / 2, pb + 78, 30, GREY, lin_a * (1 - ramp(t, 73, 74)))
    text(ctx, T("score: how far the dot is from the centre"), px0, pb - ph - 38, 30, TEAL,
         lin_a * (1 - ramp(t, 102.5, 103.5)), "l")
    text(ctx, r"$\mathrm{score}=|X_k|\,/\,N$", px0, pb - ph - 38, 34, TEAL, lin_a * ramp(t, 103.5, 104.5), "l")
    def fx_lin(fv):
        return px0 + np.asarray(fv) / 500 * (px1 - px0)
    if 39 <= t < 48.2:                                         # one tone -> one peak
        n = max(int(keys(min(t, 46), FK4) * 2) + 1, 2)
        polyline(ctx, fx_lin(FGRID[:n]), pb - np.abs(COM_PURE[:n]) / sc * ph, TEAL, 1 - ramp(t, 46, 48), 4)
        text(ctx, T("100 Hz"), fx_lin(100), pb - 0.5 / sc * ph - 34, 30, TEAL, pulse(t, 42.6, 46.5))
    if t >= 50:                                                # the mix -> three peaks
        n = max(int(keys(min(t, 69), FK4) * 2) + 1, 2)
        cm = ramp(t, 113.5, 116)
        u = FGRID[:n] / 500
        hh = lerp(np.abs(COM_MIX[:n]) / 0.3, np.interp(u, (np.arange(NB) + 0.5) / NB, STATIC), cm)
        polyline(ctx, px0 + u * (px1 - px0), pb - hh * ph, mix(TEAL, NEUTRAL, cm),
                 (1 - 0.7 * kst) * (1 - ramp(t, 116.5, 118.5)), 4)
        for fp, tp in [(100, 53.7), (250, 59.2), (400, 64.7)]:
            text(ctx, T("%d Hz" % fp), fx_lin(fp), pb - np.abs(COM_MIX[fp * 2]) / 0.3 * ph - 34, 30,
                 TEAL, ramp(t, tp, tp + 0.7) * (1 - ramp(t, 111.5, 112.5)))
    for k in range(41):                                        # only whole numbers of turns: k = 0, 1, 2, ...
        a = ramp(t, 74 + k * 0.04, 74.4 + k * 0.04) * (1 - ramp(t, 111, 112))
        xx = fx_lin(k / TM); yy = pb - np.abs(COM_MIX[int(round(k / TM * 2))]) / 0.3 * ph
        line(ctx, xx, pb, xx, yy, PURPLE, a, 3)
        dot(ctx, xx, yy, 6, PURPLE, a)
    if 39 <= t < 112:
        dot(ctx, fx_lin(f), pb - abs(c) / sc * ph, 9, RED, ramp(t, 39, 39.5) * (1 - ramp(t, 111, 112)))
    # ---- from the continuous sweep to N samples
    text(ctx, T("A recording is a finite list of N samples"), 960, 80, 56, WHITE, pulse(t, 72.5, 91.5))
    text(ctx, T("The DFT tests whole turns over the recording:  k = 0, 1, 2, ..."), 960, 160, 40,
         PURPLE, pulse(t, 74.5, 91.5))
    fa = pulse(t, 77.5, 91.5)
    text(ctx, r"$f_k=\frac{k}{T}=k\cdot\frac{f_s}{N}$", 560, 268, 60, WHITE, fa)
    text(ctx, r"$T=N/f_s\ \ \mathrm{is\ the\ length\ of\ the\ recording\ in\ seconds,}$", 830, 245, 34, GREY, fa, "l")
    text(ctx, r"$f_s\ \ \mathrm{is\ the\ sampling\ rate\ (samples\ per\ second)}$", 830, 293, 34, GREY, fa, "l")
    text(ctx, T("Here: T = 0.08 s, so the step is 1/T = 12.5 Hz, and 100 Hz is k = 8"), 960, 368, 36, TEAL,
         pulse(t, 80.5, 91.5))
    text(ctx, T("Our melody: 4 s at 44,100 Hz → N = 176,400 samples, step 0.25 Hz, 100 Hz is k = 400"), 960, 424,
         36, WHITE, pulse(t, 84, 91.5))
    # ---- the formula: the red dot is an average, the DFT is the same sum without 1/N
    fy = 185
    fw = text_size(DOTF, FSIZE)[0]
    out1 = 1 - ramp(t, 100, 101.2)
    for (u0, u1, col, t0, cap, cyy) in DOT_PARTS:
        text(ctx, DOTF, 960, fy, FSIZE, col, ramp(t, t0, t0 + 0.8) * out1, clip=(u0, u1))
        if cap:
            text(ctx, T(cap), 960 - fw / 2 + (u0 + u1) / 2 * fw, cyy, 32, col, ramp(t, t0 + 0.5, t0 + 1.3) * out1)
    a2 = ramp(t, 101, 102.2) * (1 - ramp(t, 112, 113.5))
    text(ctx, FORMULA, 960, fy, FSIZE, TEAL, a2, clip=(0, _bx))
    text(ctx, FORMULA, 960, fy, FSIZE, WHITE, a2, clip=(_bx, 1))
    text(ctx, T("The discrete Fourier transform is the same sum, without the 1/N"), 960, 42, 36, WHITE, a2)
    a3 = ramp(t, 103, 104) * (1 - ramp(t, 112, 113.5))
    text(ctx, r"$\mathrm{red\ dot}=\frac{X_k}{N}$", 720, 348, 56, RED, a3)
    text(ctx, r"$\mathrm{score}=\frac{|X_k|}{N}$", 1210, 348, 56, TEAL, a3)
    text(ctx, T("Fourier transform: how much of each frequency is inside"), 960, 434, 42, WHITE, pulse(t, 106, 113))
    # ---- spectrum bars grow
    bg = ramp(t, 116, 118.3)
    if bg > 0:
        draw_bars(ctx, STATIC * bg, px0, px1, pb, ph, NEUTRAL, 1.0)
    freq_axis(ctx, px0, px1, pb, ramp(t, 115, 116.5))
    text(ctx, T("frequency (Hz)"), 960, pb + 85, 30, GREY, ramp(t, 115, 116.5))

# =============================================================== scene 5
Z_T0 = [147.0, 155.0, 163.0]
def zone_labels(ctx, t, r, alpha):
    for k in range(3):
        a = r[k] * alpha
        text(ctx, T(ZNAME[k]), ZX[k], 185, 66, ZONE_COL[k], a)
        text(ctx, T(ZRANGE[k]), ZX[k], 252, 38, WHITE, a)
        text(ctx, T(ZWHAT[k]), ZX[k], 302, 34, GREY, a)

def s5(ctx, t):
    r = [ramp(t, z, z + 1) for z in Z_T0]
    bright = STATIC.copy()
    al = np.ones(NB)
    gh = 0.0
    for k, (tp, key) in enumerate(tl.BANDS5):
        pk = ramp(t, tp - 0.2, tp + 0.1) * (1 - ramp(t, tp + 3.9, tp + 4.4))
        if pk > 0:
            bright = lerp(bright, live(EX[key], t - tp), pk)
            al = np.where(ZONE_OF == k, 1.0, 1 - 0.75 * pk)
            gh = 0.2 * pk
    spectrum_panel(ctx, SP_BIG, bright, bar_colors(r), al, ghost=gh, zones=r)
    text(ctx, T("frequency (Hz)"), 960, SP_BIG[2] + 85, 30, GREY, 1.0)
    zone_labels(ctx, t, r, 1.0)

def mask_labels(ctx, sp, unit, a1, a0, a2):
    x0, x1, base, hh = sp
    y1 = base - unit * hh
    text(ctx, T("×1"), x0 - 22, y1, 28, WHITE, a1, "r")
    text(ctx, T("×0"), x0 - 22, base, 28, WHITE, a0, "r")
    text(ctx, T("×2"), x0 - 22, base - 2 * unit * hh, 28, WHITE, a2, "r")

# =============================================================== scene 6
STEP_NAME = ["1. Fourier transform", "2. Multiply by a mask", "3. Inverse transform"]
STEP_FORM = [r"$X=\mathcal{F}(x)$", r"$Y=H\cdot X$", r"$y=\mathcal{F}^{-1}(Y)$"]
STEP_X = [427, 960, 1493]
RULES = [r"$H(f)=0\ \ \mathrm{below\ 250\ Hz},\ \ \ H(f)=1\ \ \mathrm{above}$",
         r"$H(f)=0\ \ \mathrm{from\ 250\ Hz\ to\ 4\ kHz},\ \ \ H(f)=1\ \ \mathrm{elsewhere}$",
         r"$H(f)=0\ \ \mathrm{above\ 4\ kHz},\ \ \ H(f)=1\ \ \mathrm{below}$"]
S6_OUT = tl.S6_OUT

def step_weights(t):
    w = [0.0, 0.0, 0.0]
    for a, b, i in tl.STEPS:
        w[i] = max(w[i], pulse(t, a, b, 0.4))
    return w

def arrow(ctx, x, y0, y1, color, alpha):
    """Vertical arrow from y0 to y1."""
    if alpha <= 0.003:
        return
    line(ctx, x, y0, x, y1, color, alpha, 4)
    d = 14 if y1 < y0 else -14
    line(ctx, x, y1, x - 12, y1 + d, color, alpha, 4)
    line(ctx, x, y1, x + 12, y1 + d, color, alpha, 4)

def s6(ctx, t):
    sp = lerp4(SP_BIG, SP_SMALL, ramp(t, 175.6, 178))
    g = [1 - ramp(t, d["drop"], d["drop"] + 1.5) + ramp(t, d["ret"], d["ret"] + 1.5) for d in tl.DEMOS]
    gw = [1 - ramp(t, d["wave"], d["wave"] + 1.5) + ramp(t, d["ret"], d["ret"] + 1.5) for d in tl.DEMOS]
    Hbar = g[0] * BAR_W[0] + g[1] * BAR_W[1] + g[2] * BAR_W[2]
    # step 1: the spectrum is rebuilt from the wave
    bf = 1 - ramp(t, 178.6, 179.6) + ramp(t, 180.8, 183.3)
    bright = STATIC * Hbar * bf
    play = None
    for k, d in enumerate(tl.DEMOS):
        tp = d["play"]
        pk = ramp(t, tp - 0.2, tp + 0.1) * (1 - ramp(t, tp + 3.9, tp + 4.4))
        if pk > 0:
            bright = lerp(bright, live(EX[d["key"]], t - tp), pk)
        if 0 < t - tp < tl.CLIP:
            play = (k, (t - tp) / tl.CLIP)
    ones = [1, 1, 1]
    spectrum_panel(ctx, sp, bright, bar_colors(ones), 1.0, ghost=0.18, zones=ones,
                   axis_size=lerp(26, 24, ramp(t, 175.6, 178)))
    text(ctx, T("frequency (Hz)"), 960, sp[2] + 85, 30, GREY, 1 - ramp(t, 175, 176))
    zone_labels(ctx, t, ones, 1 - ramp(t, 175, 175.8))
    small = ramp(t, 177.6, 178.3)
    for k in range(3):
        text(ctx, T(ZNAME[k]), ZX[k], sp[2] + 72, 36, ZONE_COL[k], small)
    # the mask
    ma = ramp(t, 185, 186.3)
    unit = lerp(1.04, 0.5, ramp(t, S6_OUT + 2, S6_OUT + 4.5))
    draw_mask(ctx, g, sp, unit, ma, yoff=-60 * (1 - ma))
    sa = ramp(t, S6_OUT + 3, S6_OUT + 5.5)
    mask_labels(ctx, sp, unit, ma, small, sa)
    out = 1 - ramp(t, S6_OUT, S6_OUT + 1.5)
    ry = sp[2] - unit * sp[3] - 36
    ra = [pulse(t, d["drop"] - 0.3, d["ret"] + 1.5, 0.5) for d in tl.DEMOS]
    text(ctx, r"$\mathrm{mask}\ \ H(f)$", sp[1], ry, 32, WHITE, ma * (1 - max(ra)) * out, "r")
    for k in range(3):
        text(ctx, RULES[k], sp[1], ry, 32, ZONE_COL[k], ra[k], "r")
    # the edge of the real mask is smooth, not a step
    ea = pulse(t, 188.5, 198.6)
    if ea > 0.003:
        xe = float(fx(audio.F_LO, sp[0], sp[1])); y1 = sp[2] - unit * sp[3]
        ctx.save(); ctx.set_dash([10, 8])
        ctx.set_source_rgba(*WHITE, 0.9 * ea); ctx.set_line_width(3)
        ctx.move_to(xe, sp[2]); ctx.line_to(xe, y1); ctx.stroke()
        ctx.restore()
        for fe in (audio.F_LO * 2 ** (-audio.XO_OCT / 2), audio.F_LO * 2 ** (audio.XO_OCT / 2)):
            xx = float(fx(fe, sp[0], sp[1]))
            line(ctx, xx, sp[2], xx, sp[2] + 14, WHITE, ea, 3)
        text(ctx, T("In practice the edge is smooth: H rises from 0 to 1 between about 220 and 280 Hz"),
             960, 634, 34, WHITE, ea)
        text(ctx, T("Why leave a slope here? We will compare it with a sharp cut after listening."),
             960, 676, 28, GREY, ea)
    text(ctx, T("edges smoothed over 1/3 octave"), sp[0], ry, 28, GREY, max(ra) * ramp(t, 198.6, 199.4), "l")
    # the three steps
    sta = ramp(t, 176.2, 177.5) * out
    w = step_weights(t)
    for i in range(3):
        a = sta * (0.32 + 0.68 * w[i])
        text(ctx, T(STEP_NAME[i]), STEP_X[i], 44, 38, mix(GREY, WHITE, w[i]), a)
        text(ctx, STEP_FORM[i], STEP_X[i], 100, 44, mix(GREY, TEAL, w[i]), a)
    for xx in (693, 1227):
        text(ctx, r"$\rightarrow$", xx, 72, 44, GREY, 0.6 * sta)
    # wave panel
    wa = ramp(t, 177.6, 178.5) * (1 - ramp(t, S6_OUT + 1, S6_OUT + 2.5))
    if wa > 0.003:
        x0, x1, cy, amp = 160, 1760, 815, 115
        n4 = int(tl.CLIP * SR)
        y = X[:n4].copy()
        changed = False
        for k in range(3):
            if gw[k] < 0.999:
                y -= (1 - gw[k]) * BAND[k][:n4]; changed = True
        if changed:
            draw_wave(ctx, X, 0, tl.CLIP, x0, x1, cy, amp, WHITE, 0.22 * wa)
        draw_wave(ctx, y, 0, tl.CLIP - 1e-4, x0, x1, cy, amp, WHITE, 0.92 * wa)
        if play:
            xx = x0 + play[1] * (x1 - x0)
            line(ctx, xx, cy - amp - 12, xx, cy + amp + 12, ZONE_COL[play[0]], wa, 4)
        up = w[0] * wa * ramp(t, 179.8, 180.6)
        arrow(ctx, 185, 688, 622, TEAL, up)
        text(ctx, T("wave → spectrum"), 215, 655, 34, TEAL, up, "l")
        down = max(pulse(t, d["wave"] - 0.8, d["ret"] + 0.5, 0.5) for d in tl.DEMOS) * wa
        arrow(ctx, 185, 622, 688, TEAL, down)
        text(ctx, T("lengths + phases → wave"), 215, 655, 34, TEAL, down, "l")
        for k, d in enumerate(tl.DEMOS):
            text(ctx, T("%s  =  version %d" % (d["label"], k + 1)), x1, 653, 44, ZONE_COL[k],
                 pulse(t, d["wave"] + 0.3, d["ret"] + 0.5) * wa, "r")
    draw_sliders(ctx, ones, sa)

# =============================================================== scene 6, code
# (code, comment, coloured spans, appear time, recipe step)
CODE = [("X = np.fft.rfft(x)", "# complex spectrum: N/2 + 1 numbers X[k]", [(4, 15)], 2.0, 0),
        ("f = np.fft.rfftfreq(N, 1 / fs)", "# frequency of each k in Hz: k * fs / N", [(4, 19)], 4.5, 0),
        ("H = smooth_step(f, 250.0)", "# real mask: 0 below 250 Hz, 1 above", [(4, 15)], 8.0, 1),
        ("Y = H * X", "# scale every complex coefficient", [], 11.0, 1),
        ("y = np.fft.irfft(Y, N)", "# inverse transform: N real samples", [(4, 16)], 14.5, 2)]
REAL = [r"$x\ \mathrm{is\ real}\ \ \Rightarrow\ \ X_{N-k}=\overline{X_k}\ \ \ \mathrm{(negative\ frequencies\ mirror\ the\ positive\ ones)}$",
        r"$\mathtt{rfft}\ \mathrm{keeps\ only}\ \ k=0,\ldots,N/2;\ \ \ \mathtt{irfft}\ \mathrm{rebuilds\ the\ mirrored\ half\ as\ complex\ conjugates}$",
        r"$H\ \mathrm{is\ real,\ so}\ \ Y_k=H_kX_k\ \ \mathrm{keeps\ this\ symmetry}\ \ \Rightarrow\ \ y\ \mathrm{is\ real}$"]

def s6code(ctx, t):
    s6(ctx, tl.S6_OUT)                                        # the picture we come from and return to
    ov = ramp(t, 0, 1.2) * (1 - ramp(t, 28.6, 30))
    rect(ctx, 0, 135, W, H, BG, ov)
    w = [pulse(t, 1.8, 7.8, 0.4), pulse(t, 7.8, 14.3, 0.4), pulse(t, 14.3, 19.5, 0.4)]
    for i in range(3):
        text(ctx, T(STEP_NAME[i]), STEP_X[i], 44, 38, WHITE, 0.9 * w[i] * ov)
        text(ctx, STEP_FORM[i], STEP_X[i], 100, 44, TEAL, 0.9 * w[i] * ov)
    text(ctx, T("The same three steps in Python (NumPy):"), 170, 210, 44, WHITE, ov * ramp(t, 0.8, 1.8), "l")
    cw = mono_advance(34)
    for i, (src, com_, spans, t0, st) in enumerate(CODE):
        y = 305 + i * 62
        a = ov * ramp(t, t0, t0 + 0.7) * (0.6 + 0.4 * max(w[st], ramp(t, 19.5, 20.5)))
        code(ctx, src, 170, y, 34, a, WHITE, [(p, q, TEAL) for p, q in spans])
        code(ctx, com_, 170 + 33 * cw, y, 34, 0.9 * a, GREY)
    text(ctx, T("Why is the output a real signal?"), 170, 665, 42, TEAL, ov * ramp(t, 19.5, 20.5), "l")
    for i, string in enumerate(REAL):
        text(ctx, string, 170, 742 + i * 66, 34, WHITE, ov * ramp(t, 21 + 2.2 * i, 22 + 2.2 * i), "l")

# =============================================================== scene 7
def s7(ctx, t, recording=None, elapsed=0):
    sp = SP_SMALL
    g = [float(v) for v in tl.gains(t)]
    if recording is not None:
        g[2] = 1-float(audio.treble_cut(elapsed))
    Hbar = g[0] * BAR_W[0] + g[1] * BAR_W[1] + g[2] * BAR_W[2]
    pk = ramp(t, tl.SL0 - 0.1, tl.SL0 + 0.2) * (1 - ramp(t, 235.7, 236.4))
    bright = np.clip(STATIC * Hbar, 0, 1.15)
    if recording is not None:
        bright = lerp(bright,live(recording,elapsed-1,.12),ramp(elapsed,.5,1.1))
    elif pk > 0:
        bright = lerp(bright, live(S["sliders"], t - tl.SL0, REF * 0.55), pk)
    ones = [1, 1, 1]
    spectrum_panel(ctx, sp, bright, bar_colors(ones), 1.0, ghost=0.18, zones=ones, axis_size=24)
    for k in range(3):
        text(ctx, T(ZNAME[k]), ZX[k], sp[2] + 72, 36, ZONE_COL[k], 1.0)
    draw_mask(ctx, g, sp, 0.5)
    mask_labels(ctx, sp, 0.5, 1.0, 1.0, 1.0)
    draw_sliders(ctx, g, 1.0)
    question = ("Can we turn down the hiss without losing the voice?" if elapsed<4 else
                "Treble down. Can you still hear the hiss?" if elapsed<7 else
                "The voice and the hiss share frequencies.")
    text(ctx,T(question),960,83,48,WHITE,ramp(t,234.2,235.4))


from functools import lru_cache
from extras import phase, gibbs, noise_scene, ai_scene
_intro = lru_cache(None)(audio.noisy_intro)


def sliders_to_speech(ctx,t):
    if t<8.4:
        s7(ctx,240,_intro(),t)
    else:
        noise_scene(ctx,t)
    if 7.8<t<9:
        rect(ctx,0,0,W,H,BG,1-ramp(abs(t-8.4),0,.6))


DRAW = {"s0": s0, "s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s6code": s6code, "s7": s7}
DRAW.update(phase=phase, gibbs=gibbs, noise_scene=sliders_to_speech, ai_scene=ai_scene)

def draw_frame(ctx, fn, t):
    """Draw scene function fn at its local time t."""
    clear(ctx)
    DRAW[fn](ctx, t)
