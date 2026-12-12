"""Assemble the review cut. Lock narration to video-frame boundaries in PCM."""

import subprocess as sp
import sys
import tempfile
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe

ff = get_ffmpeg_exe()
out = Path("render/CrossCheck_preview.mp4")
segments = [
    Path("render") / name
    for name in ("segment1_tong.mp4", "segment2_kevin.mp4", "segment3_yuhao.mp4")
]
with tempfile.TemporaryDirectory(dir=out.parent) as folder:
    audio = Path(folder) / "mix.raw"
    temp = Path(folder) / "cut.mp4"
    with audio.open("wb") as mix:
        for src, frames in zip(segments, [3873, 5418, 3951]):
            pcm = sp.check_output(
                [
                    ff,
                    "-loglevel",
                    "error",
                    "-i",
                    src,
                    "-vn",
                    "-ac",
                    "2",
                    "-ar",
                    "48000",
                    "-f",
                    "s16le",
                    "-",
                ]
            )
            size = frames * 1600 * 4
            if abs(len(pcm) - size) > 48000 * 4 * 0.25:
                raise ValueError(f"Recheck segment durations for {src}")
            mix.write(pcm[:size].ljust(size, b"\0"))
    if "--audio-only" in sys.argv:
        inputs = ["-i", out]
        video = ["-map", "0:v", "-map", "1:a", "-c:v", "copy"]
    else:
        inputs = [v for src in segments for v in ("-i", src)]
        video = [
            "-filter_complex",
            "[0:v]fps=30[v0];[1:v]fps=30[v1];[2:v]fps=30[v2];[v0][v1][v2]concat=n=3:v=1:a=0[v]",
            "-map",
            "[v]",
            "-map",
            "3:a",
            "-c:v",
            "libx264",
            "-threads",
            "6",
            "-preset",
            "veryfast",
            "-crf",
            "16",
        ]
    sp.run(
        [
            ff,
            "-loglevel",
            "error",
            *inputs,
            "-f",
            "s16le",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-i",
            audio,
            *video,
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            temp,
        ],
        check=True,
    )
    temp.replace(out)
