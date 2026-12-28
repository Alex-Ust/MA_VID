"""Render the video.

    python render.py                 # everything -> ../out/equalizer.mp4
    python render.py s3_tones        # re-render one part, then re-join
    python render.py --frames 12.5 s4_fourier:27.5   # save single frames as PNG (video time, or part:local time)
"""
import os, subprocess, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "out")
PARTS = os.path.join(OUT, "parts")
ENC = ["-c:v", "libx264", "-crf", "18", "-threads", "3", "-preset", "veryfast", "-pix_fmt", "yuv420p"]

def render_scene(name):
    import timeline as tl, scenes, gfx
    fn, a, b = next((fn, a, b) for n, fn, a, b in tl.PARTS if n == name)
    tmp = os.path.join(PARTS, name + ".tmp.mp4"); dst = os.path.join(PARTS, name + ".mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
           "-s", "%dx%d" % (gfx.W, gfx.H), "-r", str(tl.FPS), "-i", "-", *ENC, "-r", str(tl.FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = gfx.new_surface(); ctx = gfx.cairo.Context(surf)
    n = int(round((b - a) * tl.FPS)); t0 = time.time()
    for i in range(n):
        scenes.draw_frame(ctx, fn, a + i / tl.FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg failed on " + name)
    os.replace(tmp, dst)
    return "%s: %d frames in %.0f s" % (name, n, time.time() - t0)

def join():
    import timeline as tl, audio
    from scipy.io import wavfile
    import captions
    subs = os.path.join(OUT, "english.srt")
    captions.write(subs)
    lst = os.path.join(PARTS, "list.txt")
    with open(lst, "w") as f:
        for n, _, _, _ in tl.PARTS:
            if not os.path.isfile(os.path.join(PARTS, n + ".mp4")):
                raise FileNotFoundError("Render missing part first: " + n)
            f.write("file '%s.mp4'\n" % n)
    silent = os.path.join(OUT, "video_silent.mp4"); wav = os.path.join(OUT, "audio.wav")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    wavfile.write(wav, audio.SR, (audio.soundtrack() * 32767).astype(np.int16))
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-i", subs, "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-disposition:s:0", "default",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", os.path.join(OUT, "equalizer.mp4")])
    print("done ->", os.path.normpath(os.path.join(OUT, "equalizer.mp4")))

def frames(specs):
    """specs: video times in seconds, or part:local-time, e.g. s4_fourier:27.5"""
    import timeline as tl, scenes, gfx
    d = os.path.join(OUT, "frames"); os.makedirs(d, exist_ok=True)
    surf = gfx.new_surface(); ctx = gfx.cairo.Context(surf)
    for spec in specs:
        if ":" in spec:
            name, loc = spec.split(":"); loc = float(loc)
            fn = next(fn for n, fn, a, b in tl.PARTS if n == name)
        else:
            name, fn, loc = tl.locate(float(spec))
        scenes.draw_frame(ctx, fn, loc); surf.flush()
        surf.write_to_png(os.path.join(d, "%s_%07.2f.png" % (name, loc)))
    print("frames in", os.path.normpath(d))

if __name__ == "__main__":
    os.makedirs(PARTS, exist_ok=True)
    args = sys.argv[1:]
    if args and args[0] == "--frames":
        frames(args[1:])
    else:
        import timeline as tl
        nojoin = "--nojoin" in args
        args = [a for a in args if a != "--nojoin"]
        names = args or [n for n, _, _, _ in tl.PARTS]
        with Pool(min(len(names), 4)) as pool:
            for msg in pool.imap_unordered(render_scene, names):
                print(msg, flush=True)
        if not nojoin:
            join()
