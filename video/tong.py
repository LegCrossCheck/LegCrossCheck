"""Timed shots for the original 129.108 s Tong take."""

from studio import *
from film import font, ease, mint, blue, white, sub, purple, ir, app, mask
from PIL import ImageDraw, ImageFilter
import subprocess, sys
from imageio_ffmpeg import get_ffmpeg_exe


def move(a, b):
    return ease((t - a) / (b - a))


def text(x, y, s, n=40, c=white, b=560, a="lm"):
    d.text((x, y), s, font=font(n, b), fill=c, anchor=a)


def title(tag, s):
    text(124, 105, tag, 27, mint, 630)
    text(120, 191, s, 69, white, 655)


def dot(x, y, c, r=8):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def call(p, x, y, label, c=mint):
    u, v = project(p)
    side = 1 if x > u else -1
    d.line([(u, v), (x - side * 65, y), (x, y)], c, 3)
    dot(u, v, c)
    text(x + side * 21, y, label, 36, white, 550, "lm" if side == 1 else "rm")


def halo(x, y, c, r=60):
    size = int(2 * r)
    layer = Image.new("RGBA", (size, size))
    q = ImageDraw.Draw(layer)
    for j in range(48, 0, -1):
        a = r * j / 48
        q.ellipse(
            (r - a, r - a, r + a, r + a), fill=c + f"{int(215 * (1 - j / 48) ** 3):02x}"
        )
    im.paste(layer, (int(x - r), int(y - r)), layer)


def expose():
    global im, d
    im = finish()
    d = ImageDraw.Draw(im)


def unit(k, p, r, s=1, c=(1, 1, 1)):
    for h in (k, k + "lid"):
        draw(h, p, r, s, c)
    draw("led", p, r, s, glow=0.22)


def hero():
    u = move(0, 9)
    begin(16 + 36 * u, 35 + 7 * u, 108 - 10 * u, (1340, 520), roll=-11)
    unit("B", (0, 0, 0), X(180))
    expose()
    if t >= 2.15:
        text(124, 380, "CS 437      /      FINAL PROJECT", 28, mint, 620)
        text(114, 518 + 30 * (1 - move(2.15, 2.72)), "CrossCheck", 123, white, 695)
    if 5.65 < t < 8.76:
        text(126, 885, "Tong Li", 44, white, 625)
        text(127, 940, "Hardware", 31, mint)
    halo(*project([0.52, 0.25, 19.4]), ir, 90)


def loft(name, rows, col):
    from scipy.interpolate import PchipInterpolator

    a = []
    vals = np.array(rows)
    Zs = np.linspace(vals[0, 0], vals[-1, 0], 55)
    for z, x, y, w, h in PchipInterpolator(vals[:, 0], vals)(Zs):
        v = np.linspace(0, 2 * np.pi, 49)
        a.append(
            np.stack([x + w * np.cos(v), y + h * np.sin(v), np.full_like(v, z)], 1)
        )
    q = np.array(a)
    f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 4, 3)
    make(name, item(f[:, [0, 1, 2]], col), item(f[:, [0, 2, 3]], col))


loft(
    "shin",
    [
        (0, 0, 0, 39, 41),
        (53, 0, 2, 38, 41),
        (100, 0, 5, 41, 46),
        (165, 0, 9, 49, 54),
        (237, 0, 12, 57, 63),
        (285, 0, 12, 58, 65),
        (342, 0, 5, 52, 54),
        (389, 0, 0, 55, 56),
        (419, 0, 0, 49, 47),
        (440, 0, 0, 33, 32),
        (450, 0, 0, 1, 1),
    ],
    "677588",
)
loft(
    "shoe",
    [
        (4, 0, -71, 1, 1),
        (5, 0, -71, 45, 118),
        (18, 0, -71, 51, 127),
        (38, 0, -71, 52, 126),
        (55, 0, -62, 49, 108),
        (76, 0, -20, 44, 67),
        (100, 0, 0, 37, 40),
        (115, 0, 0, 1, 1),
    ],
    "97a8be",
)
make(
    "seat",
    cube((520, 450, 43), "273043", (0, 249, 418)),
    cube((460, 374, 60), "364153", (0, 255, 454)),
)
make("strap", solid(tm.creation.annulus(37, 45, 23), "202836"))


def legshot():
    wear = t >= 100
    cross = (
        move(12.53, 13.75)
        - move(13.77, 14.54)
        + move(16.77, 18.25)
        - move(21.45, 22.69)
        if not wear
        else move(105.84, 107.38) - move(109.1, 110.2)
    )
    bounce = (
        (
            move(14.2, 14.46)
            - move(15.26, 15.65)
            + move(22.48, 22.77)
            - move(25.37, 25.96)
        )
        * (1 - cos(t * 18))
        * 15
        if not wear
        else 0
    )
    on = move(32.58, 33.55)
    if wear:
        begin(
            42 - 52 * move(100.4, 106),
            10,
            375 + 198 * move(104.5, 107.45),
            (953, 564),
            target=(0, 0, 171),
        )
    elif t < 31.36:
        begin(
            32 - 48 * move(8.76, 29.9),
            12,
            796 - 57 * move(16, 30),
            (1260, 560),
            target=(0, 0, 286),
        )
    else:
        begin(
            -26 + 52 * move(31.36, 41.6),
            9,
            518 + 241 * move(31.36, 35.8),
            (652, 560),
            target=(0, 0, 259),
        )
    if not wear:
        draw("seat")
    leds = []
    for j in [-1, 1]:
        # Camera faces the wearer. Their right leg starts on screen left.
        a = cross if j == -1 else 0
        knee = np.array([j * 123 + 251 * a, -81 * a, 503 + 102 * a + bounce])
        ankle = np.array([j * 123 + 370 * a, -146 * a, 82 + 121 * a + bounce])
        v = knee - ankle
        r = Y(np.degrees(np.arctan2(v[0], v[2]))) @ X(
            -np.degrees(np.arctan2(v[1], np.hypot(v[0], v[2])))
        )
        hip = np.array([j * 115, 325, 510])
        h = hip - knee
        draw(
            "sphere",
            (hip + knee) / 2,
            Z(-np.degrees(np.arctan2(h[0], h[1])))
            @ X(np.degrees(np.arctan2(h[2], np.linalg.norm(h[:2])))),
            (66, np.linalg.norm(h) / 2 + 46, 64),
            "526176",
        )
        draw("shin", ankle, r, (1, 1, np.linalg.norm(v) / 409))
        draw("shoe", ankle - [0, 0, 82 - bounce * 0.12], X(bounce * 0.25))
        if on:
            p = ankle + r @ [0, 0, 54]
            draw("strap", p, r, (1.02, 1.16, on))
            q = p + r @ [j * (58 + 71 * (1 - on)), 0, 0]
            rot = r @ Y(90) @ X(180 if j == 1 else 0)
            unit("A" if j == 1 else "B", q, rot, on)
            leds.append(project(q + rot @ [0, 0, -19]))
    expose()
    if wear:
        seen = 107.38 <= t < 110.2
        col = "#FF565B" if seen else "#628CFF"
        if seen:
            d.line([tuple(x) for x in leds], ir, 4)
            dot(*(leds[0] + (leds[1] - leds[0]) * (t * 2 % 1)), white, 5)
        for x, y in leds:
            halo(x, y, col, 78)
            dot(x, y, col, 9)
        text(
            100,
            142,
            "IR link" if seen else "No IR link" if t >= 105.7 else "Ankle strap",
            55,
            col if t >= 105.7 else white,
            635,
        )
    elif t >= 31.36:
        text(1340, 532, "Two ankle sensors", 48) if t < 35.68 else None
        if t >= 35.68:
            x = int(1420 + 540 * (1 - move(35.68, 36.54)))
            im.paste(app, (x, 183), mask)
            if t >= 37.1:
                d.rounded_rectangle((1340, 827, 1820, 923), 24, "#142739", mint, 2)
                text(1580, 874, "Gentle reminder", 34, mint, 600, "mm")
    elif t < 16.75:
        text(123, 460, str(round(8 * move(9.16, 10.29))) + "+ hours", 118, mint, 660)
        text(129, 581, "Sitting each day", 43)
    else:
        title(
            "DAILY HABITS",
            "Leg crossing"
            if t < 22.39
            else "Leg bouncing"
            if t < 26.27
            else "Unconscious habits",
        )


def pair():
    u = move(41.54, 50.38)
    begin(23 - 41 * u, 43, 114, (960, 516))
    for j, k in enumerate(["A", "B"]):
        unit(
            k,
            (
                (j * 2 - 1) * 47 * cos(radians(23 - 41 * u)),
                (j * 2 - 1) * 47 * sin(radians(23 - 41 * u)),
                0,
            ),
            X(180) @ Z((-1 + 2 * j) * 12),
        )
    expose()
    for j, s in enumerate(["Case A   /   Left", "Case B   /   Right"]):
        text(
            510 + j * 900,
            924,
            s,
            43,
            mint if t >= [46.74, 48.96][j] else white,
            600,
            "mm",
        )


def detail():
    # Macro views keep small parts legible during the short component list.
    keys = ["feather", "imu", "led", "rx", "battery"]
    centers = [
        [1, -1, 0],
        [-11, -18, -3],
        [0.52, -0.25, -15.6],
        [-11, 18, -3],
        [-10, -1, 8],
    ]
    i = sum(t >= v for v in [54.32, 55.9, 57.36, 58.87])
    start = [50.38, 54.32, 55.9, 57.36, 58.87][i]
    u = move(start, [54.32, 55.9, 57.36, 58.87, 63.34][i])
    angle = [-30, -18, -26, 13, -31][i] + [32, 21, 19, 18, 36][i] * u
    begin(angle, 35 + 13 * u, [65, 39, 14, 39, 54][i], (1300, 527), roll=-10)
    r = [np.eye(3), X(90), X(143), X(-90), Z(90)][i]
    draw(keys[i], -r @ centers[i], r, glow=0.18 if i == 2 else 0)
    expose()
    col = [mint, purple, ir, ir, blue][i]
    text(
        123,
        364,
        ["MICROCONTROLLER", "MOTION", "TRANSMITTER", "RECEIVER", "POWER"][i],
        28,
        col,
        665,
    )
    text(
        117,
        493,
        ["Feather", "9-axis IMU", "IR LED", "IR receiver", "LiPo battery"][i],
        89,
        white,
        660,
    )
    text(
        123,
        615,
        ["ESP32-S3", "Acceleration + rotation", "38 kHz", "TSSP77038", "500 mAh"][i],
        45,
        col,
    )
    if i == 2:
        halo(1300, 510, ir, 270)


def stack():
    u = move(64.65, 67.4)
    begin(
        29 - 44 * move(63.34, 70.05),
        25 - 7 * u,
        104 + 94 * u,
        (960, 562),
        target=(0, 0, 7 * u),
    )
    levels = [
        ("B", -50),
        ("led", -50),
        ("imu", -25),
        ("rx", -25),
        ("proto", -10),
        ("feather", 12),
        ("battery", 30),
        ("Blid", 59),
    ]
    for k, z in levels:
        draw(k, (0, 0, z * u))
    expose()
    if u > 0.86:
        for k, x, y, label, col in [
            (7, 1360, 150, "Lid", sub),
            (6, 565, 325, "Battery", blue),
            (5, 1360, 525, "Feather", mint),
            (4, 565, 655, "Proto Wing", mint),
            (0, 1360, 887, "Housing", sub),
        ]:
            call(
                (
                    [17, -12, 13]
                    if k == 7
                    else [-14, -5, 8]
                    if k == 6
                    else [17, -8, 0]
                    if k == 5
                    else [-17, -6, -6]
                    if k == 4
                    else [26, -16, 0]
                )
                + np.array([0, 0, levels[k][1] * u]),
                x,
                y,
                label,
                col,
            )
    else:
        title("ASSEMBLY", "Board stack")


def compare():
    begin(0, 63 + 18 * move(70, 77.58), 113, (960, 585))
    for j, k in enumerate(["A", "B"]):
        p = np.array([(2 * j - 1) * 47, 0, 0])
        draw(k, p)
        for h in ("proto", "feather"):
            draw(h, p, c=(0.66, 0.72, 0.8))
        for h in ("imu", "rx"):
            draw(
                h,
                p + [0, 0, 12 * move(73.72, 75.43)],
                X(180 * (1 - j)),
                glow=0.82 * move(73.7, 74.9),
            )
    expose()
    for j in range(2):
        text(510 + j * 900, 127, ["Case A", "Case B"][j], 48, white, 610, "mm")
    if t >= 74.3:
        for j in range(2):
            for h in (-1, 1):
                p = [(2 * j - 1) * 47 - 11, h * 18, 12]
                x, y = project(p)
                col = purple if h == (1 - 2 * j) else ir
                v = y - h * 163
                d.line([(x, y), (x, v)], col, 3)
                dot(x, y, col)
                text(x + 15, v, "IMU" if col == purple else "IR receiver", 30, col)


def iterations():
    begin(0, 54, 350, (960, 565))
    for i in range(9):
        u = move(77.65 + 0.16 * i, 78.24 + 0.16 * i)
        if u:
            draw(
                "B",
                ((i - 4) * 65, 0, -32 * (1 - u)),
                X(180) @ Z(25),
                u * 0.77,
                c=(0.56, 0.66, 0.74) if i < 8 else (1, 1.6, 1.4),
            )
    expose()
    title("ENCLOSURE", "Nine design iterations")
    for i in range(9):
        if t > 77.98 + 0.16 * i:
            text(
                960 + (i - 4) * 200,
                766,
                "v" + str(i + 1),
                39,
                mint if i == 8 else sub,
                610,
                "mm",
            )


def materials():
    begin(0, 28 + 22 * move(81.1, 93.56), 115, (960, 551))
    for j in [-1, 1]:
        unit(
            "B",
            (j * 46, 0, 0),
            X(180) @ Z(-22),
            c=(4.0, 3.55, 3.06) if j < 0 else (1, 1, 1),
        )
    expose()
    title("INFRARED", "Light leakage")
    for j in [-1, 1]:
        text(
            960 + j * 430,
            931,
            "Light plastic" if j < 0 else "Black plastic",
            42,
            white,
            600,
            "mm",
        )
        if t >= 85.18:
            u = move(85.18, 87.45)
            p = project([46 * j, 0, 19])
            q = project([46 * j + 39, -18, 5])
            v = p + (q - p) * u * (1 if j < 0 else 0.56)
            d.line([tuple(p), tuple(v)], ir, 4)
            halo(*p, ir, 110)
            dot(*(p + (v - p) * (t * 1.2 % 1)), white, 6)
            if u == 1:
                halo(*v, ir if j < 0 else mint, 78)
                text(
                    v[0] + (25 if j < 0 else 0),
                    v[1] + 64,
                    "Leak" if j < 0 else "Blocked",
                    31,
                    ir if j < 0 else mint,
                    610,
                    "mm",
                )


def section():
    begin(0, 8, 26 - 6 * move(93.56, 97.12), (1110, 540), target=(0, 0, 0))
    draw("led", (-0.52, -0.25, -15.6), X(180), glow=0.22)
    for j in [-1, 1]:
        draw("cube", (j * 6.43, 0, -1), s=(7.56, 9, 2), c="303a4e")
        draw("cube", (j * 3.88, 0, -4.48), s=(1.36, 8, 5), c="455066")
    expose()
    title("CROSS SECTION", "IR shielding")
    call((3.88, -4, -5), 1550, 914, "Shield tube", mint)
    call((-2, -1, 2), 685, 468, "IR LED", ir)
    halo(*project((0, 0, 3.7)), ir, 206)
    if t >= 96.78:
        for i in [-1, 0, 1]:
            p = project((0, 0, 4))
            q = project((i * 3, 0, 9.4))
            v = p + (q - p) * move(96.78, 97.62)
            d.line([tuple(p), tuple(v)], ir, 4)
            dot(*(p + (v - p) * (t * 1.7 % 1)), white, 6)


def power():
    u = move(111.86, 124.75)
    begin(34 - 56 * u, 42 + 12 * u, 66, (1325, 519), target=(-10, -1, 8), roll=-14)
    draw("battery")
    expose()
    text(126, 315, "500 mAh    /    LiPo", 34, blue)
    if t >= 115.42:
        text(110, 477, "≈ 5 hours", 122, white, 655)
        text(126, 605, "Continuous Bluetooth", 39, sub)
    if t >= 119.42:
        text(126, 772, "Radio", 34, blue, 640)
        text(126, 837, "Largest power draw", 34, white)
        for j in range(3):
            r = 38 + j * 22
            d.arc(
                (268 - r, 770 - r, 268 + r, 770 + r),
                -35,
                35,
                blue if (t * 2) % 3 > j else "#324468",
                5,
            )


def frame(sec):
    global t
    t = sec
    prog["sweep"].value = sin(t * 0.58) * 0.65
    if t < 8.76:
        hero()
    elif t < 41.54:
        legshot()
    elif t < 50.38:
        pair()
    elif t < 63.34:
        detail()
    elif t < 69.94:
        stack()
    elif t < 77.58:
        compare()
    elif t < 81.07:
        iterations()
    elif t < 93.56:
        materials()
    elif t < 100.4:
        section()
    elif t < 111.86:
        legshot()
    elif t < 124.74:
        power()
    else:
        begin(-23 + 17 * move(124.74, 128.5), 36, 103, (1330, 522), roll=-9)
        unit("B", (0, 0, 0), X(180))
        expose()
        text(116, 540, "Circuit & sensing", 77, white, 650)
    alpha = move(0, 0.86) * (1 - move(127.68, 128.5))
    if alpha < 1:
        return Image.blend(Image.new("RGB", im.size), im, alpha)
    return im


if __name__ == "__main__":
    times = [
        7,
        11,
        13.7,
        19,
        24,
        30,
        34,
        38,
        47,
        52,
        55,
        56.6,
        58,
        60,
        64,
        68,
        76,
        80,
        89,
        98,
        104,
        108,
        121,
        126,
    ]
    sheet = Image.new("RGB", (1440, 2160))
    for i, t0 in enumerate(times):
        sheet.paste(
            frame(t0).resize((480, 270), Image.Resampling.LANCZOS),
            (480 * (i % 3), 270 * (i // 3)),
        )
    sheet.save("render/contact_sheet_seg1.png")
    if "render" in sys.argv:
        p = subprocess.Popen(
            [
                get_ffmpeg_exe(),
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pixel_format",
                "rgb24",
                "-video_size",
                "1920x1080",
                "-framerate",
                "30",
                "-i",
                "-",
                "-i",
                "sources_for_demo/tong.m4a",
                "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=10,afade=t=out:st=127.48:d=0.22,apad",
                "-shortest",
                "-ar",
                "48000",
                "-ac",
                "2",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-c:v",
                "libx264",
                "-threads",
                "6",
                "-preset",
                "veryfast",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "render/segment1_tong.mp4",
            ],
            stdin=subprocess.PIPE,
        )
        for i in range(3873):
            p.stdin.write(frame(i / 30).tobytes())
            if i % 300 == 0:
                print(i, flush=True)
        p.stdin.close()
        assert p.wait() == 0
