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
    if t<15:
        label(c,'Can we recover the three volume settings?' if t<9 else
              'How much of the 100 Hz tone is in this mix?',90,WHITE,51)
        for j,(f,g,col) in enumerate([(100,1,BASS),(250,.7,TREB),(400,.5,TEAL)]):
            y = 225+158*j
            a = ramp(t,3*j,3*j+.4)*(1-ramp(t,8.5,10))
            wave(c,f'{f} Hz',y,g*np.sin(f*theta),col,54,a)
            label(c,f'{g:.1f}',y,col,38,1810,a)
        wave(c,'Mix',760-440*ramp(t,9,11),mix,WHITE,52,ramp(t,8,9))
        label(c,'Target amplitude at 100 Hz',540,BASS,43,a=ramp(t,10,11))
        for x,s in [(495,'100 Hz alone  →  1'),(960,'Other tones  →  0'),(1425,'Full mix  →  1')]:
            label(c,s,680,WHITE,34,x,ramp(t,11,12))
        label(c,'All three sines start at zero and rise.',833,GREY,32,a=ramp(t,11,12))
        return
    if t<38:
        title = ('Can we just add the samples?' if t<21 else
                 'A trough tells us as much as a peak' if t<27 else
                 'How much should each sample count?' if t<33 else
                 'Use the reference height as the weight')
        label(c,title,90,WHITE,51)
        wave(c,'100 Hz',250,tone,BASS)
        if t>=21:
            wave(c,'Reference',479,tone,TREB)
        for i in ([30,90] if t<27 else [30,50,60,90]):
            x=px[i+120] if t<27 else px[i+120*[30,50,60,90].index(i)]
            line(c,x,157,x,566 if t>=21 else 350,GREY,.6)
            dot(c,x,250-65*tone[i],9,BASS)
            if t>=21:
                dot(c,x,479-65*tone[i],9,TREB)
        if t<21:
            label(c,'Peak   +1                Trough   −1',465,BASS,46)
            label(c,'1 + (−1) = 0',625,WHITE,54)
            label(c,'A full cycle adds up to zero, even when the tone is loud.',793,WHITE,37)
        elif t<27:
            label(c,'At a peak, keep the sign. At a trough, flip it.',675,WHITE,42)
            label(c,'Peak   +1 → +1                Trough   −1 → +1',818,TEAL,41)
        else:
            for j,(name,w) in enumerate([('Peak','1'),('Halfway','0.5'),('Zero','0'),('Trough','−1')]):
                x=px[[30,170,300,450][j]]
                label(c,name,635,GREY,33,x)
                label(c,('× ' if t>=33 else '')+w,711,TREB,41,x)
            label(c,'Sample × reference = contribution' if t>=33 else
                  'Near zero, even a loud 100 Hz tone barely moves the sample.',841,WHITE,37)
        return
    other = t>=49
    signal = tests[9] if other else tone
    label(c,'Does a 250 Hz tone fool our test?' if other else
          'Calibrate the test with a 100 Hz sine of amplitude 1',91,WHITE,48)
    wave(c,'250 Hz' if other else '100 Hz',244,signal,BASS)
    wave(c,'100 Hz test',447,tone,TREB)
    progress = ramp(t,49,53) if other else ramp(t,38,42)
    area(c,651,signal*tone,progress)
    if progress<1:
        i=int(480*progress)
        line(c,px[i],145,px[i],742,WHITE,.6)
        for y,v,h,col in [(244,signal,65,BASS),(447,tone,65,TREB),(651,signal*tone,85,WHITE)]:
            dot(c,px[i],y-h*v[i],8,col)
    if other:
        for i in (15,135):
            line(c,px[i],145,px[i],733,GREY,.7)
            for y,v,h,col in [(244,signal,65,BASS),(447,tone,65,TREB),(651,signal*tone,85,WHITE)]:
                dot(c,px[i],y-h*v[i],9,col)
        label(c,'10 ms later the reference repeats, but 250 Hz flips sign.',805,WHITE,36)
        label(c,'Each green area has a red partner. Total = 0',886,TEAL,36,a=ramp(t,54,55))
    elif t<43:
        label(c,'Both peaks and troughs now add to the total.',831,TEAL,39)
    else:
        label(c,'The average of a squared sine is 0.5 over whole cycles.',797,WHITE,36)
        label(c,'Amplitude = 2 × average product = 2 × 0.5 = 1',878,TEAL,38)


def scan(c,t):
    label(c,'Back to our mix: test each frequency' if t<80 else
          'We recovered all three amplitudes',95,WHITE,49)
    label(c,'Twice the average product over 40 ms',538,GREY,30)
    i = int(np.interp(t,[60,63,66,70,72,77,78,82,84],[0,0,3,3,9,9,15,15,19]))
    wave(c,'Mixture',257,mix,BASS,43)
    wave(c,f'Try {frequencies[i]} Hz',435,tests[i],TREB,56)
    line(c,335,817,1730,817,GREY,.7)
    label(c,'Amplitude',685,WHITE,35,194)
    for j,f in enumerate(frequencies):
        x = 372+69*j
        if j==i:
            rect(c,x-30,565,x+30,820,TREB,.13)
        if j<=i:
            h = max(3,220*scores[j])
            rect(c,x-17,817-h,x+17,817,TEAL)
            if scores[j]>.1:
                label(c,f'{scores[j]:.1f}',780-h,TEAL,33,x)
        if f%100==0 or f==250:
            label(c,str(f),855,GREY,28,x)
    label(c,'100 Hz test:  1 + 0 + 0 = 1' if 66<=t<70 else
          '250 Hz test:  0 + 0.7 + 0 = 0.7' if 72<=t<77 else
          '400 Hz test:  0 + 0 + 0.5 = 0.5' if 78<=t<82 else
          'One more cycle in 40 ms means a 25 Hz step.',910,WHITE,33)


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
        label(c,'Twice the average product, written as an integral',106,WHITE,54)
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
