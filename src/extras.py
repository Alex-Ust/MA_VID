"""Three experiments. All times are local seconds."""
from functools import lru_cache
import numpy as np
from scipy.special import sici
from gfx import (text, T, line, dot, polyline, rect, draw_wave, WHITE, GREY,
                 TEAL, TREB, BASS, PURPLE, RED, BG)
from timeline import ramp
import audio
from experiment import hiss, selective, F
from gfx import cairo


def label(c, s, y, color=WHITE, size=40, x=960, a=1):
    text(c, s if s.startswith('$') else T(s), x, y, size, color, a)


def axis(c, y, left=190, right=1730):
    line(c, left, y, right, y, GREY, .5, 2)


def curtain(c, t, end):
    rect(c, 0, 0, 1920, 1080, BG, 1-ramp(t,0,.6)+ramp(t,end-.8,end))


@lru_cache(None)
def reversal():
    x = audio.excerpt(audio.build()['x'])
    return [(v, np.fft.rfft(v)) for v in (x,x[::-1])]


def phase(c,t):
    label(c,'Why does phase matter?',90,WHITE,62)
    pairs = reversal()
    if t < 21:
        for i,(v,z) in enumerate(pairs):
            col = [BASS,TREB][i]
            y = 310+285*i*(1-ramp(t,13,16)) + 130*ramp(t,13,16)
            a = (1 if not i else ramp(t,6.5,7.5))
            label(c,['Forward','Reversed'][i],y-115,col,36,a=a*(1-ramp(t,12,13)))
            axis(c,y)
            p = np.clip((t-2-6*i)/4,0,1)
            draw_wave(c,v,0,4,190,1730,y,95,col,a*(1-ramp(t,12,13)),bright_to=190+1540*p)
            # Peak magnitude in each 5 Hz interval from 0 to 4 kHz.
            m = abs(z[:16000]).reshape(800,20).max(1)
            polyline(c,np.linspace(190,1730,800),y-205*np.sqrt(m/m.max()),col,
                     ramp(t,12,13),5-i*2)
        label(c,'Same magnitudes. Different sound.',797,TEAL,46,a=ramp(t,15,16))
        label(c,'0 – 4 kHz',535,GREY,30,a=ramp(t,15,16))
    else:
        label(c,r'$X_k=|X_k|\,e^{i\varphi_k}$',220,TEAL,58)
        k = np.argmax(abs(pairs[0][1][1:]))+1
        for i,(_,z) in enumerate(pairs):
            x = 570+780*i
            col = [BASS,TREB][i]
            theta = np.linspace(0,2*np.pi,240)
            axis(c,495,x-210,x+210)
            line(c,x,300,x,690,GREY,.6)
            polyline(c,x+155*np.cos(theta),495-155*np.sin(theta),GREY,.55,2)
            phi = np.angle(z[k])*ramp(t,22,27)
            u = np.linspace(0,phi,80)
            polyline(c,x+55*np.cos(u),495-55*np.sin(u),col,1,4)
            end = (x+155*np.cos(phi),495-155*np.sin(phi))
            line(c,x,495,*end,col,1,6)
            dot(c,*end,10,col)
            label(c,['Forward','Reversed'][i],720,col,37,x)
        if t<30:
            label(c,'One frequency, %.2f Hz   ·   length = magnitude   ·   angle = phase'%(k/4),837)
        else:
            label(c,r'$y[n]=x[N-1-n]\quad\Longrightarrow\quad Y_k=e^{2\pi i k/N}\,\overline{X_k}$',815,WHITE,44)
            label(c,r'$|Y_k|=|X_k|$',902,TEAL,47,a=ramp(t,36,37))
    curtain(c,t,45)


def gibbs(c,t):
    label(c,'Why does a sharp filter ring?',85,WHITE,60)
    if t<24:
        label(c,r'$h(t)=\int_{-f_c}^{f_c} e^{2\pi i f t}\,df$',220,BASS,52)
        axis(c,610,140,820)
        axis(c,505,1040,1780)
        line(c,1410,320,1410,660,GREY,.6)
        polyline(c,[140,320,320,640,640,820],[610,610,380,380,610,610],BASS)
        for x,s in [(320,'$-f_c$'),(640,'$f_c$')]:
            label(c,s,661,GREY,37,x)
        label(c,'Frequency',745,BASS,37,480)
        label(c,'Time',745,TREB,37,1410)
        label(c,r'$\longrightarrow$',490,WHITE,65,930)
        u = np.linspace(-5,5,800)[:int(800*ramp(t,5,14))]
        polyline(c,1410+74*u,505-181*np.sinc(u),TREB)
        label(c,r'$h(t)=\frac{\sin(2\pi f_c t)}{\pi t},\qquad h(0)=2f_c$',855,TEAL,53,a=ramp(t,10,12))
    else:
        # Exact response to a unit step. A Gaussian edge is a convolution
        # of the frequency mask with a Gaussian, hence damping in time.
        fc = 4+10*ramp(t,29,40)
        sigma = 3*ramp(t,44,54)
        x = np.linspace(-.4,.4,1601)
        px = 960+x*1900
        sharp = .5+sici(2*np.pi*fc*x)[0]/np.pi
        from scipy.special import ndtr
        from scipy.integrate import cumulative_trapezoid
        if sigma:
            h = 2*fc*np.sinc(2*fc*x)*np.exp(-2*(np.pi*sigma*x)**2)
            y = cumulative_trapezoid(h,x,initial=0)
            y /= y[-1]
        else:
            y = sharp
        label(c,'Unit step   ·   cutoff %.1f Hz'%fc,202,BASS,40)
        polyline(c,[200,960,960,1720],[735,735,385,385],GREY,.6,3)
        axis(c,385)
        axis(c,735)
        for val in (0,1):
            label(c,str(val),735-350*val,GREY,34,144)
        polyline(c,px,735-350*sharp,RED,1-.75*ramp(t,44,54))
        if sigma:
            polyline(c,px,735-350*y,TEAL)
            f = np.linspace(0,28,300)
            polyline(c,255+18*f,530-166*ndtr((fc-f)/sigma),TEAL)
            label(c,'Smooth edge',580,TEAL,32,510)
        ix = np.argmax(y)
        dot(c,px[ix],735-350*y[ix],9,TEAL if sigma else RED)
        label(c,'Overshoot   %.2f%%'%((y[ix]-1)*100),290,TEAL if sigma else RED,40,1390)
        label(c,'Gibbs phenomenon' if not sigma else 'A wider transition reduces ringing',860,WHITE,46)
    curtain(c,t,60)


@lru_cache(None)
def spectrum_image(ai, filtered):
    z, mask = (selective() if ai else hiss())[-2:]
    mag = abs(z[F<3600])
    if filtered:
        mag *= mask[F<3600]
    level = np.clip((20*np.log10(mag+1e-8)+80)/56,0,1)
    palette = np.array([[13,18,30],[29,44,77],[46,123,155],[93,215,181],[255,217,102]])
    rgb = np.stack([np.interp(level,np.linspace(0,1,5),channel)
                    for channel in palette.T],axis=-1)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32,1500,360)
    buf = np.frombuffer(surf.get_data(),dtype='uint8').reshape(360,1500,4)
    rows = np.linspace(len(level)-1,0,360).astype(int)
    cols = np.linspace(0,level.shape[1]-1,1500).astype(int)
    buf[:,:,:3] = rgb[rows[:,None],cols,::-1]
    buf[:,:,3] = 255
    surf.mark_dirty()
    return surf


def compare(c,t,ai):
    replay = 32 if ai else 26
    after = t >= replay+7
    playing = 2<=t<9 or replay<=t<replay+14
    title = 'Can we mute just the alarm?' if ai else 'Can we remove white noise?'
    label(c,title,86,WHITE,58)
    if ai:
        status = 'Alarm muted   ·   bell and speech kept' if after else 'Speech   +   bell   +   alarm'
        if 9<=t<18:
            status = 'Five frequency bands  →  12 neurons  →  two scores'
        elif 18<=t<25:
            status = 'Detected events in the mixed recording'
        elif 25<=t<32:
            status = 'Reduce the alarm frequencies only while it sounds'
    else:
        status = 'Noise reduction ON' if after else 'Speech   +   white noise'
        if 9<=t<16:
            status = 'Brightness shows the strength of each frequency'
        elif 16<=t<26:
            status = 'Estimate the hiss from one second of noise alone'
    label(c,status,195,TEAL if after else TREB,39)
    start = replay+7 if after else replay if t>=replay else 2
    pos = np.clip((t-start)/7,0,1) if playing else np.clip((t-9)/(replay-9),0,1)
    x = 245+1500*pos
    for side in [False,True]:
        if side and not (after or replay-6<=t<replay):
            continue
        c.save()
        if side and not after:
            c.rectangle(245,280,1500*ramp(t,replay-6,replay-1),360)
            c.clip()
        c.set_source_surface(spectrum_image(ai,side),245,280)
        c.paint()
        c.restore()
    for k in range(4):
        label(c,str(k)+' kHz',640-k*100,GREY,27,174)
    for k in range(8):
        label(c,str(k)+' s',674,GREY,26,245+1500*k/7)
    if ai:
        scores = selective()[2]
        for j,(name,col) in enumerate([('Alarm',RED),('Bell',TEAL)]):
            y = 770+j*88
            label(c,name,y,col,32,158)
            axis(c,y,245,1745)
            if t>=9:
                active = scores[:,j]>.5
                edges = np.flatnonzero(np.diff(np.r_[False,active,False]))
                for a,b in edges.reshape(-1,2):
                    left,right = 245+1500*np.array([a,b])/len(active)
                    rect(c,left,y-14,right,y+14,col,.22 if after and not j else .95)
                    if after and not j:
                        line(c,left,y-14,right,y+14,RED,1,3)
    else:
        if 9<=t<26:
            label(c,'Short Fourier transforms reveal how the sound changes over time.',787,WHITE,36)
            label(c,'Keep strong components. Turn down those near the noise floor.',865,TEAL,35,a=ramp(t,15,16))
        else:
            label(c,'Same recording   ·   same playback gain',800,WHITE,37)
            label(c,'Some speech detail is lost with the hiss.',872,GREY,32,a=float(after))
    if playing or 9<=t<replay-6:
        line(c,x,268,x,890 if ai else 646,WHITE,.9,4)
    curtain(c,t,replay+16)


def noise_scene(c,t):
    compare(c,t,False)


def ai_scene(c,t):
    compare(c,t,True)
