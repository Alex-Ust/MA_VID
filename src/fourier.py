"""Measure a tone by comparing waves over the same 40 ms interval."""
import numpy as np
from gfx import (BG, WHITE, GREY, BASS, TREB, TEAL, RED, PURPLE,
                 line, rect, polyline, dot)
from extras import label, curtain
from timeline import ramp

T = .04
u = np.linspace(0, 1, 481)
px = 365 + 1350*u
theta = 2*np.pi*T*u
tone = np.sin(100*theta)
frequencies = np.arange(25, 501, 25)
tests = np.sin(frequencies[:,None]*theta)
mix = tone + .7*np.sin(250*theta) + .5*np.sin(400*theta)
# Exclude the repeated endpoint in the rectangular quadrature rule.
scores = 2*np.mean(tests[:,:-1]*mix[:-1], axis=1)


def wave(c, name, y, signal, color, height=65, alpha=1):
    label(c,name,y,color,34,205,alpha)
    line(c,365,y,1715,y,GREY,.52*alpha)
    polyline(c,px,y-height*signal,color,alpha,4)


def area(c, y, product, progress):
    line(c,365,y,1715,y,GREY,.6)
    label(c,'Product',y,WHITE,34,205)
    n = 1+int(progress*(len(u)-1))
    for sign,col in [(1,TEAL),(-1,RED)]:
        a = np.maximum(0,sign*product[:n])
        c.new_path()
        c.move_to(px[0],y)
        for x,v in zip(px[:n],a):
            c.line_to(x,y-85*sign*v)
        c.line_to(px[n-1],y)
        c.close_path()
        c.set_source_rgba(*col,.66)
        c.fill()
    polyline(c,px[:n],y-85*product[:n],WHITE,1,2)


def compare(c,t):
    f = 50 if t<10 or 23<=t<43 else 75 if t<16 else 100
    trial = np.sin(f*theta)
    title = ('Which frequency is hiding in this wave?' if t<23 else
             'Multiply the two samples at each instant' if t<35 else
             'Add the signed areas' if t<43 else 'What changes at 100 Hz?')
    label(c,title,93,WHITE,55)
    wave(c,'Recording',254,tone,BASS)
    wave(c,f'Try {f} Hz',464,trial,TREB,alpha=ramp(t,3,4))
    if t<23:
        label(c,'0',570,GREY,28,365)
        label(c,'40 ms',570,GREY,28,1715)
        label(c,'Four cycles in 0.04 seconds',687,BASS,43)
        label(c,{50:'Two cycles. Too slow.',75:'Three cycles. Still too slow.',
                 100:'Four cycles. Every peak lines up.'}[f],774,TREB,43,a=ramp(t,4,5))
        if t>=16:
            for x in px[30::120]:
                line(c,x,189,x,399,TEAL,.65,3)
                for y in [189,399]:
                    dot(c,x,y,8,TEAL)
        label(c,'How could a computer check the match?',880,WHITE,40,a=ramp(t,19,20))
        return
    p = trial*tone
    if t<35:
        # Pause on a positive product and a negative product.
        progress = np.interp(t,[23,25,28,30,33,35],[0,.075,.075,.175,.175,1])
    else:
        progress = 1 if t<43 else ramp(t,43,48)
    area(c,675,p,progress)
    if progress<1:
        i = int(progress*480)
        line(c,px[i],160,px[i],770,WHITE,.6,2)
        for y,s,h,col in [(254,tone,65,BASS),(464,trial,65,TREB),(675,p,85,WHITE)]:
            dot(c,px[i],y-h*s[i],9,col)
    if t<35:
        label(c,'Same signs  →  positive',851,TEAL,39,560)
        label(c,'Opposite signs  →  negative',851,RED,39,1370)
    elif t<50:
        label(c,'Equal areas cancel. Score = 0' if t<43 else
              'Even two negative samples give a positive product.',850,TEAL,41)
    else:
        label(c,r'$S(f)=\frac{2}{T}\int_0^T x(t)\,\sin(2\pi f t)\,dt$',843,TEAL,47)
        label(c,'The integral adds the areas. The scale makes this match score 1.',937,WHITE,31)


def scan(c,t):
    label(c,'What if three tones play together?',95,WHITE,56)
    i = int(np.interp(t,[60,63,66,69,72,75,78,81,83],[0,0,3,3,9,9,15,15,19]))
    wave(c,'Mixture',257,mix,BASS,43)
    wave(c,f'Try {frequencies[i]} Hz',435,tests[i],TREB,56)
    line(c,335,817,1730,817,GREY,.7)
    label(c,'Score',685,WHITE,35,194)
    for j,f in enumerate(frequencies):
        x = 372+69*j
        if j==i:
            rect(c,x-30,565,x+30,820,TREB,.13)
        if j<=i:
            h = max(3,220*scores[j])
            rect(c,x-17,817-h,x+17,817,TEAL)
            if scores[j]>.1:
                label(c,f'{f} Hz',780-h,TEAL,33,x)
        if f%100==0:
            label(c,str(f),855,GREY,28,x)
    label(c,'One more cycle in 40 ms means a 25 Hz step.',925,WHITE,33)


def shifted(c,t):
    if t >= 112:
        label(c,'Combine both scores with Pythagoras',92,WHITE,55)
        angle = np.pi/2*(1-.65*ramp(t,112,117)+.3*ramp(t,119,124))
        a,b = np.sin(angle),np.cos(angle)
        wave(c,'Recording',237,np.sin(100*theta+angle),BASS,57)
        x,y = 370,795
        end,top = x+385*a,y-385*b
        line(c,x,y,end,y,TEAL,1,7)
        line(c,end,y,end,top,TREB,1,7)
        line(c,x,y,end,top,BASS,1,6)
        if b>.07:
            polyline(c,[end-20,end-20,end],[y,y-20,y-20],GREY,1,2)
        dot(c,end,top,9,WHITE)
        label(c,'A = %.2f'%a,y+42,TEAL,34,(x+end)/2)
        label(c,'B = %.2f'%b,(top+y)/2,TREB,34,end+111)
        label(c,'1',(y+top)/2-36,BASS,42,(x+end)/2-32)
        label(c,r'$\sqrt{A^2+B^2}=1$',546,BASS,59,1355)
        label(c,'The two scores change.',670,WHITE,39,1355)
        label(c,'The length stays the same.',744,WHITE,39,1355)
        return
    shift = ramp(t,89,95)
    angle = np.pi/2*shift
    signal = np.sin(100*theta+angle)
    label(c,'Same frequency, different starting point',91,WHITE,54)
    wave(c,'Recording',228,signal,BASS)
    wave(c,'Sine',406,tone,TREB)
    if t<102:
        area(c,627,signal*tone,1)
        label(c,'Sine score   %.2f'%np.cos(angle),808,TREB,43)
        label(c,'The score vanished. The tone is still here.',895,WHITE,38,a=ramp(t,95,96))
    else:
        wave(c,'Cosine',578,np.cos(100*theta),TEAL)
        for x in px[::120]:
            line(c,x,163,x,513,TEAL,.4)
        label(c,'Sine score   B = 0',715,TREB,37,565)
        label(c,'Cosine score   A = 1',715,TEAL,37,1360)
        label(c,'A cosine starts a quarter cycle ahead of a sine.',842,WHITE,42)


def summary(c,t):
    if t<142:
        label(c,'Two comparisons, one Fourier coefficient',106,WHITE,54)
        label(c,r'$A=\frac{2}{T}\int_0^T x(t)\cos(2\pi ft)\,dt$',280,TEAL,49)
        label(c,r'$B=\frac{2}{T}\int_0^T x(t)\sin(2\pi ft)\,dt$',460,TREB,49)
        label(c,r'$e^{-i\theta}=\cos\theta-i\sin\theta$',625,WHITE,44,a=ramp(t,130,131))
        label(c,r'$X(f)=\int_0^T x(t)e^{-2\pi i ft}\,dt=\frac{T}{2}(A-iB)$',
              791,BASS,48,a=ramp(t,134,135))
        label(c,'The real and imaginary parts store both comparisons.',924,WHITE,34,a=ramp(t,136,137))
    else:
        label(c,'From a curve to a list of samples',102,WHITE,56)
        wave(c,'Recording',281,tone,BASS,85)
        for x,v in zip(px[::8],tone[::8]):
            dot(c,x,281-85*v,7,TREB,ramp(t,142,144))
        label(c,'With N samples, replace the integral by a sum.',465,WHITE,40)
        label(c,r'$X_k=\sum_{n=0}^{N-1}x_n\,e^{-2\pi i kn/N},\qquad f_k=\frac{k}{T}$',
              637,BASS,54,a=ramp(t,145,146))
        label(c,'Four seconds of music   →   176,400 samples   →   0.25 Hz spacing',
              805,TEAL,38,a=ramp(t,149,150))
        label(c,'Does the strength alone tell us how a recording sounds?',912,WHITE,37,a=ramp(t,154,155))


def s4(c,t):
    if t<60:
        compare(c,t)
    elif t<86:
        scan(c,t)
    elif t<126:
        shifted(c,t)
    else:
        summary(c,t)
    curtain(c,t,159)
