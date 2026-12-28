# Audio equalizer video: sources

Everything needed to rebuild `equalizer.mp4` (1920x1080, 30 fps, 6:08).

## Requirements

- Python 3.9+
- `pip install -r requirements.txt` (numpy, scipy, matplotlib, pycairo; `cairocffi` works instead of pycairo)
- `ffmpeg` on the PATH

No LaTeX installation is needed: formulas are typeset with matplotlib's built-in Computer Modern mathtext.

## Build

    cd src
    python render.py                      # all parts -> ../out/equalizer.mp4 (about 5 min on 2 cores)
    python render.py s3_tones             # re-render one part and re-join
    python render.py --frames 12.5 s4_fourier:27.5    # single frames to ../out/frames (video time, or part:local time)
    python audio.py                       # only the soundtrack -> ../out/audio.wav

Parts: s0_title, s1_hook, s2_numbers, s3_tones, s4_fourier, s5_spectrum, s6_equalizer, s6_code, s6_outro, s7_sliders.
Each part is drawn by a scene function with its own clock; the table `PARTS` in `timeline.py` says which
stretch of that clock is shown, so a part can be made longer or shorter without touching the others.

## Files

| File | What it does |
| --- | --- |
| `src/timeline.py` | All timings shared by picture and sound, slider keyframes |
| `src/melody.py` | Synthesizes the demo melody |
| `src/audio.py` | The equalizer itself (FFT, mask, inverse FFT) and the soundtrack |
| `src/textimg.py` | Text and formulas as images |
| `src/gfx.py` | Drawing helpers: text, curves, waveforms, spectrum bars |
| `src/scenes.py` | The seven scenes |
| `src/render.py` | Renders scenes, joins them, adds sound |
| `narration.md` | Voice-over script with timecodes |

## Changing things

- Timing of sounds and titles: `timeline.py` and the `pulse(t, start, end)` calls in `scenes.py` (times there are on the scene's own clock).
- Authors on the title card: `s0` in `scenes.py`.
- The five lines of code shown in the video are `remove_bass` in `audio.py`.
- Band borders (250 Hz, 4 kHz): `F_LO`, `F_HI` in `audio.py`.
- Colours: top of `gfx.py`.
- Adding your voice: `ffmpeg -i out/equalizer.mp4 -i voice.wav -filter_complex "[0:a][1:a]amix=inputs=2:normalize=0[a]" -map 0:v -map "[a]" -c:v copy -c:a aac final.mp4`
