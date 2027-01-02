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
    label(c,'Could we rebuild the sound from the bars alone?' if t<36 else 'How our EQ turns a frequency down',90,WHITE,53)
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
            gain = 1-.5*ramp(t,37,40)
            line(c,x,495,*end,col,.26,6)
            end = (x+gain*155*np.cos(phi),495-gain*155*np.sin(phi))
            line(c,x,495,*end,col,1,6)
            dot(c,*end,10,col)
            label(c,['Forward','Reversed'][i],720,col,37,x)
        if t<30:
            label(c,'One frequency, %.2f Hz   ·   length = magnitude   ·   angle = phase'%(k/4),837)
        elif t<36:
            label(c,'Same bar height. Different angles. Different playback.',835,WHITE,40)
        else:
            label(c,'Gain 0.5 halves the length and keeps the angle.',816,TEAL,40)
            label(c,'The inverse transform uses both to rebuild the wave.',897,WHITE,36)
    curtain(c,t,45)


def cutoff_demo(c,t):
    label(c,'Why did we fade out the treble?',85,WHITE,56)
    f = np.linspace(3000,5000,601)
    x = 300+(f-3000)*.66
    axis(c,665,260,1660)
    for freq in (3000,3500,4000,4500,5000):
        xx = 300+(freq-3000)*.66
        label(c,f'{freq} Hz',716,GREY,30,xx)
        line(c,xx,290,xx,665,GREY,.3)
    for v in (0,1):
        label(c,str(v),665-375*v,GREY,34,214)
    label(c,'Gain',214,WHITE,35,214)
    label(c,'Our EQ',210,TEAL,39,616)
    polyline(c,x,665-375*(1-audio.smooth_step(f,audio.F_HI)),TEAL,1,6)
    a = ramp(t,4,5)
    label(c,'Sharp cut',210,RED,39,1310,a)
    polyline(c,[300,960,960,1620],[290,290,665,665],RED,a,4)
    label(c,'Both filters remove the highs. What changes in the wave?',854,WHITE,39,a=a)


@lru_cache(None)
def softened_step(fc,width):
    # A smooth low-pass is a weighted average of ideal low-passes.
    # Integrate the actual EQ mask by subdividing its transition in octaves.
    edges = fc*2**np.linspace(-width/2,width/2,97)
    weights = np.diff(audio.smooth_step(edges,fc,width))
    cuts = np.sqrt(edges[:-1]*edges[1:])
    x = np.linspace(-.4,.4,1601)
    return .5 + weights @ sici(2*np.pi*cuts[:,None]*x)[0]/np.pi


def gibbs(c,t):
    if t>=51:
        label(c,'Look farther from the jump',85,WHITE,56)
        label(c,'Sharp cut',210,RED,39,570)
        label(c,'Our EQ edge',210,TEAL,39,1310)
        x = np.linspace(-.4,.4,1601)[1000:]
        px = 200+(x-.1)*1520/.3
        axis(c,520,200,1720)
        for v in (.98,1,1.02):
            label(c,f'{v:g}',520-9000*(v-1),GREY,28,139)
        for v in (.1,.2,.3,.4):
            label(c,f'{v:g} ms',796,GREY,30,200+(v-.1)*1520/.3)
        for y,col in [(.5+sici(28*np.pi*x)[0]/np.pi,RED),
                      (softened_step(14,audio.XO_OCT)[1000:],TEAL)]:
            polyline(c,px,520-9000*(y-1),col,1,4)
        label(c,'The first peak barely changes. The later ripples fade faster.',906,WHITE,36)
    elif t<10:
        cutoff_demo(c,t)
    else:
        fc = 4+10*ramp(t,29,40)
        label(c,'What happens at a sudden jump?' if t<24 else
              'Can a higher cutoff remove the ripple?' if t<44 else
              'What if we soften the cutoff instead?',85,WHITE,54)
        x = np.linspace(-.4,.4,1601)  # ms, with fc in kHz
        px = 960+x*1900
        sharp = .5+sici(2*np.pi*fc*x)[0]/np.pi
        smooth = ramp(t,44,47)
        y = softened_step(fc,audio.XO_OCT) if smooth else sharp
        label(c,'Input',200,GREY,36,380)
        label(c,'Sharp cut',200,RED,36,780,ramp(t,14,15))
        label(c,'Our EQ edge',200,TEAL,36,1190,smooth)
        label(c,f'{fc:.1f} kHz',200,WHITE,36,1570,ramp(t,14,15))
        polyline(c,[200,960,960,1720],[735,735,385,385],GREY,.93,4)
        for val in (0,1):
            axis(c,735-350*val)
            label(c,str(val),735-350*val,GREY,34,144)
        n = int(len(x)*ramp(t,14,19))
        polyline(c,px[:n],735-350*sharp[:n],RED,1-.6*smooth,4)
        if smooth:
            polyline(c,px,735-350*y,TEAL,smooth,4)
        ix = np.argmax(y)
        a = ramp(t,19,20)
        col = TEAL if smooth else RED
        dot(c,px[ix],735-350*y[ix],9,col,a)
        label(c,'Overshoot   %.2f%%'%((y[ix]-1)*100),287,col,40,1390,a)
        label(c,'Time (ms)',814,GREY,28)
        for v in (-.4,-.2,0,.2,.4):
            label(c,'%g'%v,772,GREY,26,960+v*1900)
        label(c,'The input stops at 1.' if t<15 else
              'After the inverse transform, the output crosses above 1.' if t<24 else
              'Gibbs phenomenon: the first peak stays about 9% too high.' if t<44 else
              'A gradual cutoff reduces the ripples but affects nearby frequencies.',
              900,WHITE,35)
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
    title = 'Can we mute just the alarm?' if ai else 'When is the voice louder than the hiss?' if t<26 else 'Listen to the gaps between words'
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
            status = 'Follow one frequency from left to right'
        elif 16<=t<26:
            status = 'Use the first second of hiss as a reference' if t<20 else 'Turn down the quiet patches in each band'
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
            if t<20:
                line(c,245,590,1745,590,TEAL,.65,2)
                label(c,'At 500 Hz, bright patches alternate with a faint background.',790,WHITE,36)
            else:
                label(c,'Each short slice of time gets its own EQ settings.',790,WHITE,36)
            label(c,'Keep stronger sounds. Reduce sounds close to the hiss level.',865,TEAL,35,a=ramp(t,15,16))
        else:
            label(c,'Same recording   ·   same playback gain',800,WHITE,37)
            label(c,'Some speech detail is lost with the hiss.',872,GREY,32,a=float(after))
    if playing or 9<=t<replay-6:
        line(c,x,268,x,890 if ai else 646,WHITE,.9,4)
    curtain(c,t,replay+16)


def noise_gain_demo(c,t):
    """Follow one FFT bin through the actual denoising mask."""
    from experiment import N, SR, WINDOW
    _,_,z,mask = hiss()
    hop = N-WINDOW['noverlap']
    k = int(np.argmin(abs(F-500)))
    frames = (260,540)
    label(c,'The same equalizer, one short slice at a time',80,WHITE,52)
    if t<9:
        label(c,'Fourier transform of each 46 ms slice',195,TEAL,40)
        c.set_source_surface(spectrum_image(False,False),245,280)
        c.paint()
        xpos = 245+1500*np.interp(t,[0,3,5,8],[.1,frames[0]*hop/SR,frames[0]*hop/SR,frames[1]*hop/SR])/7
        rect(c,xpos-5,280,xpos+5,640,WHITE,.6)
        line(c,245,640-F[k]/10,1745,640-F[k]/10,TEAL,.8,3)
        label(c,'495 Hz',590,TEAL,30,156)
        for j in range(8):
            label(c,f'{j} s',680,GREY,27,245+1500*j/7)
        label(c,'One column is a spectrum. One row follows a frequency.',814,WHITE,38)
    elif t<25:
        label(c,'One frequency near 500 Hz, two moments in the recording',192,WHITE,37)
        scale=430/abs(z[k,frames[1]])
        for i,j in enumerate(frames):
            y=351+256*i
            g=mask[k,j]
            label(c,f'{j*hop/SR:.2f} s',y,WHITE,40,208)
            label(c,['Near the noise level','Well above the noise'][i],y-75,GREY,32,604)
            length=scale*abs(z[k,j])
            rect(c,390,y-18,390+length,y+18,BASS)
            a=ramp(t,12+5*i,13+5*i)
            label(c,f'× {g:.3f}',y,TREB,41,990,a)
            label(c,'→',y,WHITE,45,1160,a)
            rect(c,1260,y-18,1260+length*g,y+18,TEAL,a)
            label(c,f'Keep {100*g:.1f}%',y+70,TEAL,32,1460,a)
        label(c,'Original height   ×   gain   =   new height',815,WHITE,41)
        label(c,'The angle stays the same.',894,GREY,33,a=ramp(t,20,21))
    else:
        label(c,'Inverse Fourier transform',205,TEAL,40)
        label(c,'Filtered spectra   →   short waves   →   one recording',315,WHITE,40)
        draw_wave(c,hiss()[1],0,7,190,1730,568,154,TEAL,ramp(t,25,26),
                  bright_to=190+1540*ramp(t,26,31))
        label(c,'Overlap the slices and add them back together.',848,WHITE,38)


def noise_scene(c,t):
    if 20<=t<52:
        noise_gain_demo(c,t-20)
    else:
        compare(c,t if t<20 else t-32,False)


def switches(c,names,enabled):
    for j,(name,on) in enumerate(zip(names,enabled)):
        x=450+510*j
        col=TEAL if on else GREY
        label(c,name,398,col,43,x)
        line(c,x-64,511,x+64,511,col,.38,70)
        dot(c,x+55*(2*on-1),511,29,col)
        label(c,'ON' if on else 'OFF',605,col,33,x)


def ai_scene(c,t):
    from experiment import PARTIALS, PLAYBACK, SR, features, train
    if t<9:
        compare(c,t,True)
        return
    _,_,scores,z,_ = selective()
    if t<25:
        label(c,'What does the network actually see?',90,WHITE,53)
        label(c,'One microphone   →   46 ms of sound   →   Fourier spectrum',208,TEAL,38)
        j=round((.55 if t<17 else 1.8)*SR/512)
        vals=features(z[:,j:j+1])[0]
        label(c,'Alarm at 0.55 s' if t<17 else 'Bell at 1.80 s',325,WHITE,41)
        for k,(f,v) in enumerate(zip(np.unique(PARTIALS),vals)):
            x=360+300*k
            col=TREB if f==1880 else BASS
            rect(c,x-56,708-291*v,x+56,708,col)
            label(c,f'{v:.2f}',667-291*v,col,33,x)
            label(c,f'{int(f)} Hz',758,WHITE,32,x)
        label(c,'Five numbers per slice: log-scaled peak strengths' if t<17 else
              'Both sounds use 1,880 Hz. The other four bands help tell them apart.',879,TREB,36)
    elif t<47:
        label(c,'How do we teach it the difference?',90,WHITE,55)
        label(c,'120 synthetic examples   ·   30 of each kind',194,TEAL,41)
        for x,name in zip([530,1140,1500],['Training sound','Alarm?','Bell?']):
            label(c,name,315,GREY,36,x)
        for i,name in enumerate(['Background only','Alarm','Bell','Alarm and bell']):
            y=407+96*i
            if i==int((t-25)/3)%4:
                rect(c,235,y-40,1685,y+40,BASS,.13)
            label(c,name,y,WHITE,37,530)
            for x,v in [(1140,i%2),(1500,i//2)]:
                label(c,'Yes' if v else 'No',y,TEAL if v else GREY,37,x)
        label(c,'Each example contains noise and five unrelated tones.' if t<33 else
              'Vary the loudness and shift the tones by up to 18 Hz.' if t<39 else
              'Compare both predictions with the labels. Adjust the weights.',864,WHITE,37)
    elif t<63:
        label(c,'Five inputs, twelve hidden units, two scores',96,WHITE,51)
        j=round((.55 if t<55 else 1.8)*SR/512)
        w,b,v,d=train()
        inputs=features(z[:,j:j+1])[0]
        hidden=np.tanh(inputs@w+b)
        outputs=1/(1+np.exp(-(hidden@v+d)))
        label(c,'Alarm at 0.55 s' if t<55 else 'Bell at 1.80 s',203,TEAL,38)
        cols=[(425,np.linspace(350,735,5)),(925,np.linspace(277,819,12)),(1390,[425,655])]
        for ((x,ys),(xx,zs)),weights in zip(zip(cols,cols[1:]),(w,v)):
            for a,y in enumerate(ys):
                for bidx,yy in enumerate(zs):
                    q=weights[a,bidx]
                    line(c,x,y,xx,yy,BASS if q>0 else TREB,.12+.38*min(abs(q),1),2)
        for (x,ys),vals in zip(cols,(inputs,hidden,outputs)):
            for y,val in zip(ys,vals):
                dot(c,x,y,17,BASS if val>=0 else TREB,.25+.75*min(1,abs(val)))
        for y,f in zip(cols[0][1],np.unique(PARTIALS)):
            label(c,f'{int(f)} Hz',y,WHITE,30,289)
        for y,name,val in zip(cols[2][1],['Alarm','Bell'],outputs):
            label(c,f'{name}   {val:.3f}',y,TEAL if val>.5 else GREY,34,1590)
        label(c,'Each score above 0.5 switches on its detector.',905,WHITE,36)
    elif t<80:
        compare(c,18+(t-63)*.8,True)
    else:
        i=int((t-80)//7)
        label(c,'One recording. Which sounds should stay?',104,WHITE,54)
        label(c,['Original mix','Alarm reduced','Bell reduced','Both reduced'][i],223,TEAL,43)
        switches(c,['Remaining audio','Alarm','Bell'],PLAYBACK[i])
        axis(c,755,250,1670)
        dot(c,250+1420*((t-80)%7)/7,755,10,WHITE)
        label(c,'Estimated tracks can still contain parts of the other sounds.',884,GREY,33)
    curtain(c,t,108)
