"""Shared typography, circuit drawing and recorded traces. Also accepts the legacy Kevin command."""

import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont

d = ImageDraw.Draw(Image.new("RGBA", (1920, 1080)))
t = 0.0
white, sub, mint, ir, purple, blue, line, panel = (
    "#F5F8FF",
    "#A3B1C9",
    "#4DE0C2",
    "#FFA145",
    "#AD8CFF",
    "#7FB2FF",
    "#33415A",
    "#121D31",
)
app = (
    Image.open("video/app.png")
    .convert("RGB")
    .resize((332, 698), Image.Resampling.LANCZOS)
)
mask = Image.new("L", app.size)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, 331, 697), 50, 255)


@lru_cache(None)
def font(n, b):
    f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", n)
    f.set_variation_by_axes([100, 28, 400, b])
    return f


def txt(x, y, s, n=32, c=white, a="lm", b=510):
    d.text((x, y), s, font=font(n, b), fill=c, anchor=a)


def box(x, y, w, h, c=panel, o=line, r=24):
    d.rounded_rectangle((x, y, x + w, y + h), r, c, o, 2)


def path(p, c=sub, w=4):
    d.line(p, c, w, joint="curve")


def dot(x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), c)


def arrow(x, y, X, Y, c, w=5):
    path([(x, y), (X, Y)], c, w)
    a = math.atan2(Y - y, X - x)
    d.polygon(
        [(X, Y)]
        + [(X - 20 * math.cos(a + i), Y - 20 * math.sin(a + i)) for i in [-0.47, 0.47]],
        c,
    )


def ease(x):
    u = max(0, min(x, 1))
    return u * u * (3 - 2 * u)


def earth(x, y, c):
    for i in range(3):
        path([(x - 22 + i * 7, y + 9 * i), (x + 22 - i * 7, y + 9 * i)], c, 3)


def resistor(x, y, dx, dy, c):
    path(
        [
            (x + dx * i / 8 + dy * v / 100, y + dy * i / 8 + dx * v / 100)
            for i, v in enumerate([0, -10, 10, -10, 10, -10, 10, -10, 0])
        ],
        c,
        4,
    )


def circuit():
    tx = ir if t < 24.85 else sub
    rx = mint if t < 6.4 or 24.85 <= t < 36.18 else sub
    imu = purple if t < 6.4 or t >= 36.18 else sub
    box(120, 340, 455, 476, panel, blue)
    txt(163, 407, "Feather", 54, white, b=660)
    txt(165, 470, "ESP32-S3", 32, blue)
    for y, s, c in [(548, "D9", tx), (656, "D5", rx), (760, "I²C", imu)]:
        txt(530, y, s, 30, c, "rm")
        dot(575, y, 8, c)
    box(115, 885, 465, 75, panel, line, 16)
    txt(348, 923, "500 mAh LiPo   /   JST", 29, white, "mm")
    path([(345, 817), (345, 885)], blue)
    path([(575, 548), (687, 548)], tx)
    resistor(687, 548, 100, 0, tx)
    txt(737, 502, "1 kΩ", 27, tx, "mm")
    path([(787, 548), (912, 548)], tx)
    q = ir if 11.14 <= t < 24.85 else tx
    if 11.14 <= t < 24.85:
        d.ellipse((864, 459, 1040, 635), fill="#442B1C", outline=q, width=3)
        path([(855, 548), (912, 548)], q)
    path([(912, 497), (912, 595)], q, 8)
    path([(912, 526), (990, 466), (990, 429)], q)
    arrow(912, 565, 990, 621, q)
    path([(990, 621), (990, 634)], q)
    earth(990, 634, q)
    txt(1060, 550, "PN2222", 36, q)
    txt(990, 253, "3V", 28, tx, "mm")
    path([(990, 276), (990, 289)], tx)
    resistor(990, 289, 0, 76, tx)
    txt(1040, 327, "100 Ω", 28, tx)
    path([(990, 365), (990, 389)], tx)
    d.polygon([(967, 389), (1013, 389), (990, 427)], tx)
    path([(966, 428), (1014, 428)], tx)
    for dx in [0, 19]:
        arrow(1014 + dx, 401, 1044 + dx, 371, tx, 3)
    txt(1080, 408, "IR LED", 30, tx)
    path([(575, 656), (751, 656), (751, 742), (914, 742)], rx)
    box(914, 688, 365, 111, panel, rx, 14)
    txt(1096, 723, "TSSP77038", 31, rx, "mm")
    txt(1096, 766, "SIG    /    3V    /    GND", 22, sub, "mm")
    path([(575, 760), (670, 760), (670, 903), (914, 903)], imu, 7 if t >= 38.3 else 4)
    box(914, 847, 365, 111, panel, imu, 14)
    txt(1096, 882, "9DoF IMU", 31, imu, "mm")
    txt(1096, 927, "STEMMA QT", 25, imu, "mm")


# Display traces only. The study summary is independent of these animation inputs.
with np.load("video/traces.npz") as data:
    traces = [data["sit_flat"], data["bounce_R"]]


if __name__ == "__main__":
    from kevin import main

    main()
