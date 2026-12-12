import subprocess as sp, glob, numpy as np, tempfile
from scipy.io import wavfile
from imageio_ffmpeg import get_ffmpeg_exe

src = glob.glob("sources_for_demo/*.mov")[0]


def ff(*args):
    sp.run([get_ffmpeg_exe(), "-loglevel", "error", "-y", *args], check=True)


with tempfile.TemporaryDirectory() as tmp:
    path = tmp + "/audio.wav"
    ff("-i", src, "-ac", "1", path)
    r, x = wavfile.read(path)
    y = x.astype(float)

    def clip(a, b):
        return slice(round(r * a), round(r * b))

    def patch(t, a, b, g):
        v = x[clip(a, b)] * g
        ramp = np.minimum(
            1, np.minimum(np.arange(len(v)), np.arange(len(v))[::-1]) / (0.008 * r)
        )
        u = y[round(t * r) : round(t * r) + len(v)]
        u[:] = u * (1 - ramp) + v * ramp

    # Yuhao's own "turn" and "on" from later in this take.
    patch(13.31, 59.59, 59.95, 1.10)
    patch(13.64, 85.17, 85.31, 0.86)
    for start in [63.30, 87.90]:
        for offset, f in [(0, 880), (0.145, 1318.51)]:
            t = np.arange(r) / r
            v = (
                2550
                * (1 - np.exp(-t * 300))
                * np.exp(-t * 7)
                * (np.sin(2 * np.pi * f * t) + 0.19 * np.sin(4.01 * np.pi * f * t))
            )
            i = round((start + offset) * r)
            y[i : i + r] += v
    wavfile.write(path, r, np.clip(y, -32768, 32767).astype("int16"))
    ff(
        "-i",
        src,
        "-i",
        path,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=10",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "render/segment3_yuhao.mp4",
    )
