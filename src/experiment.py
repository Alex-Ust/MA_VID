"""Reproducible spectral denoising and supervised sound event detection."""
from functools import lru_cache
from pathlib import Path
import subprocess
import numpy as np
from scipy.signal import stft, istft
from scipy.ndimage import gaussian_filter, maximum_filter1d, median_filter
from scipy.special import expit
from melody import SR

N = 2048
WINDOW = dict(fs=SR, nperseg=N, noverlap=3*N//4)
F = np.fft.rfftfreq(N, 1/SR)


@lru_cache(None)
def speech():
    path = Path(__file__).resolve().parents[1] / 'assets/speech.flac'
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1',
                                   '-ar',str(SR),'-f','f32le','-'])
    v = np.frombuffer(raw, '<f4').astype(float)
    if len(v) != 7*SR:
        raise ValueError('Expected seven seconds of speech')
    return v * (.65 / abs(v).max())


def restore(z):
    return istft(z, **WINDOW)[1][:7*SR]


def snr(ref, x):
    return 20*np.log10(np.linalg.norm(ref)/np.linalg.norm(x-ref))


@lru_cache(None)
def noise_track():
    return np.random.default_rng(42).normal(0, .060, 8*SR)


@lru_cache(None)
def hiss():
    voice = speech()
    # A separate noise-only lead-in provides the power estimate.
    noise = noise_track()
    noisy = voice + noise[SR:]
    floor = abs(stft(noise[:SR], **WINDOW)[2])**2
    z = stft(noisy, **WINDOW)[2]
    power = gaussian_filter(abs(z)**2, (1,1))
    ratio = power / gaussian_filter(floor.mean(1), 4)[:,None]
    mask = gaussian_filter(np.clip(1-2/ratio, .025, 1), (.6,.6))
    return noisy, restore(z*mask), z, mask


# Each event has three partials. One is shared by both sounds.
PARTIALS = np.array([[940,1880,2820],[660,1320,1880]])


def event(kind, duration, detune=0):
    t = np.arange(round(duration*SR))/SR
    envelope = np.minimum(1,t/.012)*np.minimum(1,(duration-t)/.025)
    if kind:
        envelope *= np.exp(-3.2*t)
    tones = np.sin(2*np.pi*(PARTIALS[kind,:,None]+detune)*t)
    return envelope * (np.array([.085,.048,.03]) @ tones)


def features(z):
    # Local spectral peaks around each of the five distinct partials.
    peaks = np.array([abs(z[abs(F-f)<45]).max(0) for f in np.unique(PARTIALS)])
    return np.log1p(1000*peaks.T)/4


@lru_cache(None)
def train():
    # Two independent sigmoid outputs allow overlapping events.
    rng = np.random.default_rng(31)
    data, labels = [], []
    for i in range(120):
        x = rng.normal(0,.035,N)
        # Random distractor tones, independent of the test recording.
        t = np.arange(N)/SR
        for _ in range(5):
            x += rng.uniform(0,.045)*np.sin(2*np.pi*rng.uniform(150,3100)*t)
        y = [i%2, (i//2)%2]
        for k, active in enumerate(y):
            if active:
                x += rng.uniform(.22,1.3)*event(k,.1,rng.uniform(-18,18))[600:600+N]
        data.append(features(stft(x, **WINDOW)[2][:,2:3])[0])
        labels.append(y)
    x = np.array(data)
    w = rng.normal(0,.4,(5,12))
    v = rng.normal(0,.4,(12,2))
    b, d = np.zeros(12), np.zeros(2)
    for _ in range(1400):
        h = np.tanh(x@w+b)
        error = (expit(h@v+d)-labels)/len(x)
        delta = (error@v.T)*(1-h*h)
        w -= .35*x.T@delta
        b -= .35*delta.sum(0)
        v -= .35*h.T@error
        d -= .35*error.sum(0)
    return w,b,v,d


def separate(x):
    z = stft(x, **WINDOW)[2]
    w,b,v,d = train()
    scores = expit(np.tanh(features(z)@w+b)@v+d)
    scores = median_filter(scores, (5,1))
    mask = 1-event_mask(scores,0)
    return restore(z*mask), scores, z, mask


def event_mask(scores,kind):
    active = maximum_filter1d(scores[:,kind]>.5, 7).astype(float)
    bands = np.min(abs(F[:,None]-PARTIALS[kind]),axis=1)<60
    return gaussian_filter(bands[:,None]*active,(.5,.75))


def signals():
    alarm, bell = np.zeros(7*SR), np.zeros(7*SR)
    for start in (.42,.87,3.05,3.5,5.96,6.41):
        i = round(start*SR)
        alarm[i:i+SR//4] = event(0,.25)
    for start in (1.7,4.35):
        i = round(start*SR)
        bell[i:i+SR] = event(1,1)
    return alarm, bell


@lru_cache(None)
def selective():
    alarm, bell = signals()
    mix = speech()+alarm+bell
    return mix, *separate(mix)


@lru_cache(None)
def estimated_tracks():
    # Only the mixed recording enters the detector. Share overlapping bins.
    mix,_,scores,z,_ = selective()
    masks = np.array([event_mask(scores,k) for k in range(2)])
    masks /= np.maximum(1,masks.sum(axis=0))
    alarm,bell = [restore(z*m) for m in masks]
    return np.array([mix-alarm-bell,alarm,bell])


PLAYBACK = [(1,1,1),(1,0,1),(1,1,0),(1,0,0)]
