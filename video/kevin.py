"""Kevin's circuit and sensing sequence, in seconds from kevin.m4a."""

import sys, glob, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw
from imageio_ffmpeg import get_ffmpeg_exe
from scipy.signal import butter, sosfiltfilt
import film as f
import tong as g
from studio import (
    X,
    Y,
    Z,
    begin,
    draw,
    finish,
    make,
    np,
    prog,
    project,
    rgb,
    sin,
    cos,
    solid,
    tm,
    wire,
)
from film import mint, blue, purple, ir, white, sub, ease
from tong import text, dot, halo, unit, call


def ramp(a, b):
    return ease((t - a) / (b - a))


def expose():
    global im, d
    g.expose()
    im, d = g.im, g.d
    f.d, f.t = d, t


def label(tag, title, c=mint, x=120, y=150, size=76):
    text(x, y, tag, 27, c, 640)
    text(x - 4, y + 99, title, size, white, 665)


def line(a, b, c, w=3):
    d.line([tuple(a), tuple(b)], c, w)


def beam(a, b, c, num=4, speed=0.64, offset=0):
    a, b = np.array(a), np.array(b)
    line(a, b, tuple((rgb(c) * 114).astype(int)), 3)
    for j in range(num):
        u = (t * speed + j / num + offset) % 1
        p = a + (b - a) * u
        line(a + (b - a) * max(0, u - 0.048), p, c, 5)
        dot(*p, white, 4)
        halo(*p, c, 26)


def square(x, y, w, n, c, h=70, phase=0):
    path = [(x, y)]
    for i in range(n):
        a = x + w * i / n
        path.extend(
            [
                (a, y),
                (a, y - h),
                (a + w / n / 2, y - h),
                (a + w / n / 2, y),
                (a + w / n, y),
            ]
        )
    d.line(path, c, 4)
    u = (t * 0.56 + phase) % 1
    p = x + w * u, y - h * (u * n % 1 < 0.5)
    dot(*p, white, 6)
    halo(*p, c, 45)


def part(k, center, r, s=1, p=(0, 0, 0), **opts):
    draw(k, np.asarray(p) - r @ np.asarray(center) * s, r, s, **opts)


# Explanatory driver layout, dimensions in mm. The two resistor values use standard bands.
def driver():
    silver = "c5d0dd"
    body = tm.creation.cylinder(2.5, 5, sections=72)
    v = body.vertices.copy()
    v[:, 1] = np.maximum(v[:, 1], -1.45)
    body.vertices = v
    a = [solid(body, "222937", (0, 0, 7.6))]
    for x in [-1.27, 0, 1.27]:
        a.extend(
            [
                wire((x, 0, 5.25), (x * 2, 0, 2.6), 0.18, silver),
                wire((2 * x, 0, 2.6), (2 * x, 0, -0.7), 0.18, silver),
            ]
        )
    make("npn", *a)
    for j in [1, 2]:
        a = [
            wire((-5, 0, 1.5), (5, 0, 1.5), 0.16, silver),
            wire((-3, 0, 1.5), (3, 0, 1.5), 1.05, "ba976d"),
        ]
        for x, c in zip(
            [-2, -1, 0, 2],
            ["6f3521", "161b21", "ad3429" if j == 2 else "6f3521", "e3ba50"],
        ):
            a.append(wire((x - 0.17, 0, 1.5), (x + 0.17, 0, 1.5), 1.09, c))
        for x in [-5, 5]:
            a.append(wire((x, 0, 1.5), (x, 0, -1), 0.16, silver))
        make("res" + str(j), *a)
    make("leads", *(wire((x, 0, -1), (x, 0, 4), 0.24, silver) for x in [-1.27, 1.27]))


driver()


def intro():
    u = ramp(0, 5.8)
    begin(-25 + 42 * u, 32 + 25 * u, 98 + 20 * u, (1332, 556), roll=-7)
    for k, z in [("B", -14), ("proto", 0), ("feather", 16), ("imu", 3), ("rx", 3)]:
        draw(k, (0, 0, z * u))
    expose()
    label("CROSSCHECK", "Circuit & sensing", x=117, y=372, size=79)
    if 0.65 < t < 3.8:
        text(120, 846, "Kevin", 47, white, 650)
        text(121, 910, "Circuit & Sensing", 33, mint)


def transmit():
    u = ramp(6, 16.3)
    begin(34 - 57 * u, 32 - 10 * u, 69 - 4 * u, (1363, 570), target=(1, 0, 4))
    draw("proto", (0, 0, 7))
    draw("npn", (0, 0, 0), glow=0.26 * ramp(11.14, 11.75))
    draw("res2", (-10, 0, 0))
    draw("res1", (6, 5, 0))
    draw("leads", (9, 0, 0))
    part("led", [0.52, -0.25, -15.6], X(180), 1, [9, 0, 7.7], glow=0.24)
    expose()
    label("TRANSMIT", "LED driver", ir, y=101)
    # Display the driver branch alone next to the corresponding physical parts.
    diagram = Image.new("RGBA", (1920, 1080))
    f.d = ImageDraw.Draw(diagram)
    f.t = t
    f.circuit()
    piece = diagram.crop((582, 220, 1235, 649)).resize(
        (618, 402), Image.Resampling.LANCZOS
    )
    im.paste(piece, (132, 322), piece)
    text(131, 586, "D9", 25, ir)
    if t >= 11.14:
        call((0, -1.5, 9), 1180, 195, "PN2222", ir)
        text(119, 882, "Transistor switch", 41, ir)
    else:
        text(119, 882, "Feather   /   D9", 41, blue)


def carrier():
    u = ramp(16.3, 24.85)
    begin(26 - 38 * u, 17 + 12 * u, 17, (1350, 565), roll=-18)
    part("led", [0.52, -0.25, -15.6], X(180), glow=0.27)
    draw("leads", (0, 0, -7.55))
    expose()
    label(
        "INFRARED CARRIER",
        "38 kHz" if t >= 18.14 else "Modulation",
        ir,
        y=264,
        size=100,
    )
    if t >= 18.14:
        square(122, 641, 708, 16, ir, 122)
        text(122, 750, "26.3 µs per cycle", 33, sub)
    halo(*project([0, 0, 3.9]), ir, 165 + 31 * sin(t * 5))


def receiver():
    u = ramp(24.85, 35.88)
    begin(29 - 48 * u, 47 + 15 * u, 40 - 6 * u, (1344, 538), roll=7)
    part("rx", [-11, 18, -3], X(-90))
    expose()
    label("IR RECEIVER", "TSSP77038", mint, y=143)
    text(120, 365, "38 kHz burst", 34, ir)
    line((120, 539), (220, 539), ir)
    square(220, 539, 435, 15, ir, 85)
    line((655, 539), (753, 539), ir)
    if t >= 31.08:
        text(120, 668, "Digital output   /   D5", 34, mint)
        d.line(
            [(120, 768), (220, 768), (220, 853), (655, 853), (655, 768), (753, 768)],
            mint,
            5,
        )
        dot(220 + 435 * ((t * 0.56) % 1), 853, white, 7)
        for x in [220, 655]:
            for y in range(565, 744, 18):
                line((x, y), (x, y + 6), "#52627B", 2)


def imuport():
    u = ramp(35.88, 43.04)
    begin(9 - 18 * u, 55 + 13 * u, 70, (960, 588), roll=3)
    part("feather", [1, -1, 0], Z(0), 0.93, [-30, 0, 0])
    part("imu", [-11, -18, -3], X(90), 1.15, [34, 0, 0])
    # Stylized four-wire cable.
    for i, c in enumerate(["2a3544", "e26457", "609ff8", "e1b655"]):
        for j in range(18):

            def pt(n):
                v = n / 18
                return np.array(
                    [
                        -9 + 30 * v,
                        2.5 - i * 1.45 - 7 * sin(np.pi * v),
                        3 + 3 * sin(np.pi * v),
                    ]
                )

            a, b = pt(j), pt(j + 1)
            v = b - a
            rot = Z(np.degrees(np.arctan2(v[1], v[0]))) @ Y(
                np.degrees(np.arccos(v[2] / np.linalg.norm(v)))
            )
            draw(
                "rod",
                (a + b) / 2,
                rot,
                (0.54, 0.54, np.linalg.norm(v) + 0.12),
                c,
                0.35 * ramp(38.3, 38.8),
            )
    for x in [-9, 20]:
        draw("cube", (x, 0, 3), s=(4.4, 7.4, 3.6), c="d1dae7")
    expose()
    label("MOTION SENSOR", "I²C connection", purple, y=104)
    text(1390, 186, "9-axis IMU", 45, purple, 620)
    if t >= 38.3:
        call((6, -7, 6), 1190, 903, "STEMMA QT", purple)


def dual():
    u = ramp(43.04, 52.2)
    v = ramp(53.6, 59)
    begin(0, 21 - 11 * u, 147 + 28 * v, (960, 470 - 146 * u))
    ends = []
    for j in [-1, 1]:
        pos = np.array([j * (68 + 20 * v), 0, 0])
        r = Y(j * 90) @ Z(28 - 27 * u)
        unit("A" if j < 0 else "B", pos, r)
        ends.append(project(pos + r @ [0.52, -0.25, -19]))
    expose()
    text(120, 91, "INFRARED LINK", 26, ir, 640)
    for j, s in enumerate(["Node A", "Node B"]):
        x = 960 + (2 * j - 1) * (68 + 20 * v) * 1080 / (147 + 28 * v)
        text(x, 819 - 212 * u, s, 41, white, 630, "mm")
    if t < 48.6:
        text(960, 903, "One link, two pulse widths", 53, white, 640, "mm")
        return
    for j in range(1 + int(t >= 53.6)):
        a, b = ends[j], ends[1 - j]
        offset = np.array([0, (-1 if not j else 1) * 15])
        beam(a + offset, b + offset, ir, 3 + j * 2, 0.6)
        halo(*a, ir, 89)
        y = 788 + 163 * j
        w = 421 * (1 + j)
        text(171, y - 41, "AB"[j], 42, ir, 615)
        line((260, y), (1720, y), "#364962")
        square(330, y, w, 20 * (j + 1), ir, 78)
        if t >= 56.58:
            text(330 + w / 2, y + 43, ["0.53 ms", "1.05 ms"][j], 30, white, 580, "mm")
            for x in [330, 330 + w]:
                line((x, y + 12), (x, y + 50), sub, 2)
        if t >= 62.04:
            d.rounded_rectangle((330 + w, y - 84, 690 + w, y + 3), 10, "#2d394d")
            text(510 + w, y - 42, "Ignore own light", 28, sub, 560, "mm")


# Draw the same shin, foot and case meshes as Tong. Rotate shoes around the toe.
g.loft(
    "thigh",
    [
        (0, 0, 0, 52, 53),
        (70, 0, 0, 56, 55),
        (164, 0, 0, 62, 59),
        (305, 0, 0, 67, 63),
        (374, 0, 0, 62, 59),
        (407, 0, 0, 43, 45),
        (422, 0, 0, 1, 1),
    ],
    "526176",
)


def align(v):
    return Y(np.degrees(np.arctan2(v[0], v[2]))) @ X(
        -np.degrees(np.arctan2(v[1], np.hypot(v[0], v[2])))
    )


def legs(
    mode="still",
    amount=0,
    side=-1,
    lift=0,
    tilt=0,
    single=False,
    seat=True,
    origin=(0, 0, 0),
):
    base = np.array(origin)
    if seat:
        draw("seat", base)
    points = []
    for j in [-1] if single else [-1, 1]:
        a = amount if j == side else 0
        knee = np.array([j * 122.0, 0.0, 500.0])
        ankle = np.array([j * 122.0, 0.0, 82.0])
        foot = Z(j * 6)
        if mode == "knee":
            ankle += np.array([-j * 372, -154, 135]) * a
            knee += np.array([-j * 254, -103, 112]) * a
            foot = Z(j * (6 + 20 * a)) @ X(11 * a)
        elif mode == "ankle":
            ankle += np.array([-j * 212, -142, 58]) * a
            if j != side:
                ankle[0] -= j * 56 * amount
            knee += np.array([-j * 32, -21, 0]) * a
            foot = Z(j * (6 + 13 * a)) @ X(8 * a)
        elif mode == "four":
            ankle += np.array([-j * 258, -80, 481]) * a
            knee += np.array([j * 120, -48, 17]) * a
            foot = Z(-j * 24 * a) @ Y(-j * 77 * a)
        elif mode == "walk":
            v = sin((t - 146) * 6 + j * np.pi / 2)
            ankle += np.array(
                [0, 150 * v, 54 * max(0, cos((t - 146) * 6 + j * np.pi / 2))]
            )
            knee += np.array([0, 90 * v, 10])
        elif j == side:
            knee[1] -= tilt * 164
            knee[2] -= tilt * tilt * 31
            # The toe remains at floor height throughout the rotation.
            pitch = np.arcsin(min(lift / 190, 0.5))
            foot = foot @ X(np.degrees(pitch))
            ankle[1] -= 78 * sin(pitch)
            ankle[2] += 190 * sin(pitch) - 78 * (1 - cos(pitch))
            knee[2] += lift * 0.88
        delta = knee - ankle
        r = align(delta)
        if seat:
            hip = np.array([j * 115, 326, 517])
            v = hip - knee
            draw("thigh", base + knee, align(v), (1, 1, np.linalg.norm(v) / 410))
            draw("sphere", base + knee, s=(55, 56, 54), c="627083")
        draw("shin", base + ankle, r, (1, 1, np.linalg.norm(delta) / 409))
        draw("shoe", base + ankle - foot @ [0, 0, 82], foot)
        p = base + ankle + r @ [0, 0, 57]
        draw("strap", p, r, (1.03, 1.16, 1))
        q = p + r @ [j * 59, 0, 0]
        rot = r @ Y(90) @ X(180 if j == 1 else 0)
        unit("A" if j == 1 else "B", q, rot)
        points.append((q + rot @ [0, 0, -19], r))
    return points


def infrared(pts):
    a, b = [project(p) for p, _ in pts]
    beam(a, b, ir, 2, 1.08)
    for p in (a, b):
        halo(*p, ir, 72)
        dot(*p, ir, 8)


# Estimate cycle phase, not displacement, from the recorded acceleration peaks.
cycle = sosfiltfilt(
    butter(3, [4.5, 6.5], btype="bandpass", fs=100, output="sos"), f.traces[1]
)


def bounce(k):
    return 14 * (1 - np.clip(np.interp(k, np.arange(len(cycle)), cycle) / 0.92, -1, 1))


def graph(j, k, x=930, y=797, w=834):
    for i in range(4):
        v = y - 112 * i
        line((x, v), (x + w, v), "#35465e", 2)
        text(x - 20, v, str(i) + " g", 23, sub, 480, "rm")
    data = np.interp(np.arange(-250, 1) + k, np.arange(len(f.traces[j])), f.traces[j])
    pts = [(x + w * i / 250, y - 112 * u) for i, u in enumerate(data)]
    d.line(pts, purple if j else mint, 4, joint="curve")
    halo(*pts[-1], purple if j else mint, 52)
    dot(*pts[-1], white, 6)
    text(x, y + 70, "RIGHT ANKLE    /    ACCELERATION", 24, sub)
    text(x + w, y + 70, "2.5 s", 27, white, 550, "rm")


def measure():
    if t < 76.26:
        u = ramp(69.32, 76.26)
        begin(-36 + 24 * u, 14, 301 + 157 * u, (1320, 579), target=(-140, 0, 175))
        pts = legs(single=True, seat=False)
        expose()
        label(
            "INERTIAL MEASUREMENT",
            "100 Hz" if t >= 73.4 else "9-axis IMU",
            purple,
            y=265,
            size=96,
        )
        text(120, 553, "Acceleration", 44, white)
        if t >= 72.25:
            text(120, 625, "Angular velocity", 44, white)
        p, r = pts[0]
        o = project(p)
        for h, delta, c in [
            ("x", [-72, 0, 0], ir),
            ("y", [0, -96, 0], mint),
            ("z", [0, 0, 74], purple),
        ]:
            end = project(p + r @ delta)
            f.arrow(*o, *end, c, 5)
            text(*(end + 0.18 * (end - o)), h, 31, c, 620, "mm")
        halo(*o, purple, 80)
        return
    j = int(t >= 83.16)
    k = 271 + (t - (83.16 if j else 76.26)) * 100
    tilt = ramp(79.85, 81.51) - ramp(82.27, 83.17)
    begin(-52 + 25 * ramp(76.26, 89.28), 8, 649, (465, 539), target=(-121, 0, 248))
    p, r = legs(
        single=True,
        seat=False,
        lift=bounce(k) * ramp(83.16, 83.52) if j else 0,
        tilt=tilt,
    )[0]
    expose()
    label(
        "IMU   /   100 Hz",
        "Heel bounce" if j else "Shin tilt" if t >= 79.85 else "Sitting still",
        purple,
        x=904,
        y=156,
    )
    graph(j, k)
    if not j:
        a = project(p)
        b = project(p + r @ [0, 0, 130])
        f.arrow(*a, *b, purple, 5)
        halo(*a, purple, 55)
        f.arrow(139, 404, 139, 684, blue, 5)
        text(140, 738, "Gravity", 29, blue, 540, "mm")
    elif t >= 86.6:
        text(1765, 265, "≈ 5.35 Hz", 43, purple, 635, "rm")


# Recorded phone footage, cropped from the original OBS composition. No simulated values.
import tempfile

cache = tempfile.TemporaryDirectory()


@lru_cache(None)
def capture(start):
    src = glob.glob("sources_for_demo/*.mov")[0]
    subprocess.run(
        [
            get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-ss",
            str(start),
            "-i",
            src,
            "-t",
            "12",
            "-vf",
            "crop=480:1010:1318:56,fps=15,scale=396:834",
            "-q:v",
            "2",
            "-start_number",
            "0",
            cache.name + f"/{start}-%03d.jpg",
        ],
        check=True,
    )


phone_mask = Image.new("L", (396, 834))
ImageDraw.Draw(phone_mask).rounded_rectangle((0, 0, 395, 833), 62, 255)


def phone(sec, x=1398, y=122):
    start = 55 if sec < 70 else 81
    capture(start)
    n = int(np.clip((sec - start) * 15, 0, 179))
    with Image.open(cache.name + f"/{start}-{n:03d}.jpg") as shot:
        im.paste(shot, (x, y), phone_mask)


def bluetooth():
    u = ramp(89.28, 96.56)
    begin(0, 35 + 15 * u, 142, (960, 550))
    anchors = []
    for j in [-1, 1]:
        p = np.array([j * 79, 0, 0])
        r = X(180) @ Z(j * (32 - 43 * u))
        unit("A" if j < 0 else "B", p, r)
        anchors.append(project(p + r @ [0, 0, -19]))
    expose()
    if t >= 91.72:
        for j, a in enumerate(anchors):
            beam(a, [960 + (2 * j - 1) * 154, 558], blue, 6, 0.61)
    im.paste(f.app, (794, 173), f.mask)
    text(
        960,
        961,
        "Bluetooth Low Energy" if t >= 91.72 else "Two ankle sensors",
        50,
        blue if t >= 91.72 else white,
        615,
        "mm",
    )


def classify():
    if t < 106.5:
        u = ramp(97.38, 98.99)
        begin(18 - 35 * ramp(96.56, 106.5), 11, 863, (637, 620), target=(46, 0, 291))
        pts = legs("knee", u)
        expose()
        if t >= 98.99:
            infrared(pts)
        label(
            "CROSSING",
            "IR link detected" if t >= 98.99 else "Watching the IR link",
            ir,
            x=104,
            y=79,
            size=54,
        )
        phone(55.86 + (t - 96.56))
    elif t < 117.45:
        u = ramp(106.5, 117.45)
        k = 268 + ((t - 106.5) * 100) % 620
        begin(-36 + 27 * u, 10, 611, (348, 546), target=(-121, 0, 231))
        legs(single=True, seat=False, lift=bounce(k) * ramp(106.66, 107.37))
        expose()
        label("BOUNCING", "Motion energy", purple, x=683, y=270, size=64)
        if t > 111.8:
            text(681, 493, "2.5–9 Hz", 78, purple, 665)
        # Frequency spectrum of the measured 10.1 s heel-bounce segment.
        x = 690
        y = 766
        w = 589
        freq = np.fft.rfftfreq(len(f.traces[1]), 0.01)
        spectrum = (
            abs(
                np.fft.rfft(
                    (f.traces[1] - np.mean(f.traces[1])) * np.hanning(len(f.traces[1]))
                )
            )
            ** 2
        )
        if t >= 111.8:
            d.rounded_rectangle(
                (x + w * 2.5 / 13, y - 178, x + w * 9 / 13, y), 8, "#292244"
            )
        for hz, amp in zip(freq, spectrum):
            if hz > 13:
                break
            a = x + w * hz / 13
            line(
                (a, y),
                (a, y - max(2, amp / spectrum.max() * 158)),
                purple if 2.5 <= hz <= 9 else sub,
                3,
            )
        text(x, y + 43, "0", 24, sub)
        text(x + w, y + 43, "13 Hz", 24, sub, 520, "rm")
        phone(81.34 + t - 106.5)
    else:
        u = ramp(117.45, 124.78)
        begin(-29 + 29 * u, 9, 618, (410, 536), target=(-134, 0, 238))
        legs(single=True, seat=False, lift=14 * (1 - cos(t * 5.35 * 2 * np.pi)))
        expose()
        label("REMINDER THRESHOLD", "5 seconds", mint, x=775, y=360, size=88)
        text(
            778,
            599,
            "Reminder sent" if t >= 122.7 else "Sustained motion",
            40,
            mint if t >= 122.7 else sub,
        )
        phone(82.65 + t - 117.45)


def study():
    u = ramp(124.78, 136.76)
    begin(-28 + 51 * u, 13, 880, (1360, 547), target=(0, 0, 275))
    poses = ["still", "ankle", "knee", "four"]
    a = (t - 124.78) / 3
    i = min(3, int(a))
    v = a - i
    legs(poses[i], ease(v * 3) * ease((1 - v) * 3), 1 if i % 2 else -1)
    expose()
    label(
        "LABELED DATA",
        "One participant" if t >= 130.45 else "Test sessions",
        mint,
        size=72,
    )
    if t >= 128.04:
        text(115, 430, "≈ 1 hour", 107, mint, 660)
    if t >= 132.62:
        text(120, 610, "3 rounds", 44, white)
    if t >= 133.56:
        text(120, 695, "16 postures per round", 44, white)
    if t >= 135.24:
        text(120, 780, "10 seconds each", 44, white)


def results():
    u = ramp(136.76, 157.18)
    begin(-31 + 49 * u, 9, 866, (430, 558), target=(36, 0, 289))
    mode = "knee" if 144.67 < t < 146.05 else "walk" if 146.05 <= t < 148.7 else "still"
    lift = 14 * (1 - cos(t * 5.35 * 2 * np.pi)) * (1 - ramp(142.5, 143.9)) + 19 * (
        1 - cos(t * 11)
    ) * (ramp(148.8, 149.2) - ramp(149.9, 150.45))
    legs(
        mode,
        (ramp(144.67, 145.13) - ramp(145.69, 146.05)),
        lift=lift,
        seat=mode != "walk",
    )
    expose()
    label(
        "FLAGGED WINDOWS   /   2 SECONDS",
        "Bounce detection",
        purple,
        x=929,
        y=133,
        size=68,
    )
    for i, (s, start, pct) in enumerate(
        [
            ("Bouncing", 138.78, 100),
            ("Still", 144.2, 0),
            ("Crossed", 144.88, 0),
            ("Walking", 146.22, 0),
            ("Fidget", 149.24, 30),
        ]
    ):
        if t < start - 0.19:
            continue
        y = 385 + i * 111
        q = ramp(start, start + 1.02) * pct
        text(930, y, s, 34)
        line((1152, y), (1628, y), "#263249", 19)
        if q:
            line((1152, y), (1152 + 4.76 * q, y), purple if i == 0 else ir, 19)
        text(1795, y, ("≈ " if i == 4 else "") + f"{q:.0f}%", 38, white, 590, "rm")
    if t >= 153.16:
        text(930, 962, "Too brief to trigger a reminder", 32, sub)


def postures():
    if t < 162.18 or t >= 172.38:
        end = t >= 172.38
        u = ramp(172.38, 177.45) if end else ramp(157.18, 162.18)
        begin(28 - 49 * u, 14, 821, (1291, 562), target=(48, 0, 299))
        v = 1 - ramp(172.38, 173.78) if end else ramp(157.28, 158.95)
        pts = legs("knee", v)
        expose()
        if v > 0.95:
            infrared(pts)
        label(
            "CROSSING DETECTION",
            "Normal sitting" if end else "Crossed windows",
            ir,
            y=284,
            size=72,
        )
        if t >= (173.78 if end else 159.50):
            text(112, 548, "0" if end else "100%", 155, mint if end else ir, 680)
            text(119, 709, "False alarms" if end else "Detected", 47, white)
        return
    # Six poses, each rendered with its own centered camera to avoid optical distortion.
    begin(0, 0, 100)
    expose()
    text(103, 92, "SIX CROSSING POSTURES", 28, ir, 645)
    text(1790, 92, "100% of crossed windows", 45, mint, 645, "rm")
    for i in range(6):
        start = 162.18 + i * 0.34
        if t < start:
            continue
        x = 315 + (i // 2) * 642
        y = 360 + 435 * (i % 2)
        side = -1 if i % 2 else 1
        # Reuse the posed close-up in a contact sheet.
        rotation = 15 * ramp(162.18 + i * 0.34, 171.8)
        idx = int(rotation)
        pic = Image.blend(
            pose_image(i // 2, side, idx),
            pose_image(i // 2, side, min(idx + 1, 15)),
            rotation - idx,
        )
        im.paste(
            pic,
            (x - 296, y - 186),
            Image.fromarray(
                (
                    np.max(np.abs(np.asarray(pic, dtype=np.int16) - empty_pose), axis=2)
                    * 64
                )
                .clip(0, 255)
                .astype("uint8")
            ),
        )
        s = ["Knee", "Ankle", "Figure four"][i // 2] + (
            "   /   Right" if i % 2 else "   /   Left"
        )
        text(x, y + 185, s, 32, white, 570, "mm")
        if t >= start + 0.4:
            d.line(
                [(x + 189, y + 185), (x + 198, y + 195), (x + 217, y + 171)], mint, 5
            )


@lru_cache(None)
def pose_image(i, side, angle):
    begin(
        side * (25 - 2 * angle),
        13,
        871,
        (960, 534),
        target=(-side * 47 if i == 0 else 0, 0, 288),
    )
    legs(["knee", "ankle", "four"][i], 1, side)
    return finish().resize((592, 333), Image.Resampling.LANCZOS)


begin(0, 0, 871, (960, 534))
empty_pose = np.asarray(
    finish().resize((592, 333), Image.Resampling.LANCZOS), dtype=np.int16
)


def overview():
    begin(0, 0, 100)
    expose()
    f.t = 4
    f.circuit()
    text(120, 128, "Node circuit", 68, white, 640)
    text(1484, 392, "D9", 51, ir)
    text(1484, 450, "Transmit", 32, sub)
    text(1484, 567, "D5", 51, mint)
    text(1484, 625, "Receive", 32, sub)
    text(1484, 742, "I²C", 51, purple)
    text(1484, 800, "Motion", 32, sub)


def handoff():
    begin(-15 + 25 * ramp(177.45, 179.85), 36, 95, (1340, 558), roll=-8)
    unit("B", (0, 0, 0), X(180))
    expose()
    text(121, 538, "Live demo", 116, mint, 665)


def frame(sec):
    global t
    t = sec
    g.t = sec
    prog["sweep"].value = sin(t * 0.58) * 0.65
    for end, scene in [
        (3.8, intro),
        (6.48, overview),
        (16.3, transmit),
        (24.85, carrier),
        (35.88, receiver),
        (43.04, imuport),
        (69.32, dual),
        (89.28, measure),
        (96.56, bluetooth),
        (124.78, classify),
        (136.76, study),
        (157.18, results),
        (177.45, postures),
        (181, handoff),
    ]:
        if t < end:
            scene()
            break
    alpha = ramp(0, 0.58) * (1 - ramp(179.25, 180))
    return im if alpha == 1 else Image.blend(Image.new("RGB", im.size), im, alpha)


def main():
    times = [
        2.7,
        5,
        13,
        22,
        33,
        40,
        50,
        67,
        75,
        82,
        87,
        94,
        103,
        114,
        123,
        136,
        154,
        161,
        170,
        176,
        178.7,
    ]
    sheet = Image.new("RGB", (1440, 270 * 7))
    for i, t0 in enumerate(times):
        sheet.paste(
            frame(t0).resize((480, 270), Image.Resampling.LANCZOS),
            (480 * (i % 3), 270 * (i // 3)),
        )
    sheet.save("render/contact_sheet_seg2.png")
    frame(178.6).resize((640, 360)).save("render/handoff.png")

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
                "sources_for_demo/kevin.m4a",
                "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=10,afade=t=in:st=0.94:d=0.13,afade=t=out:st=177.05:d=0.25,apad",
                "-shortest",
                "-ar",
                "48000",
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
                "render/segment2_kevin.mp4",
            ],
            stdin=subprocess.PIPE,
        )
        for i in range(round(180.6 * 30)):
            p.stdin.write(frame(i / 30).tobytes())
            if i % 450 == 0:
                print(i, flush=True)
        p.stdin.close()
        assert p.wait() == 0


if __name__ == "__main__":
    main()
