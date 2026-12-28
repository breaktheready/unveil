#!/usr/bin/env python3
"""Draw the launch film: the worry, the pause before Publish, six findings, zero, then how to start.

    python3 docs/demo/film.py              # Korean and English
    python3 docs/demo/film.py --lang ko

Writes film-<lang>.mp4 (1920x1080, with a small synthesized score) and
film-<lang>.gif (960x540, silent as GIFs are) next to this file, and
film-<lang>.svg, the same GIF inside an SVG, which the READMEs show. The music is
made here from sine waves and noise, so there is no recording and no licence to clear.

The six findings aren't typed in: checks/demo.py runs on its made-up app and
the film draws what it found, keys masked. The rest is a drawing. Mac or Linux.
Needs what scene.py needs. This isn't part of the kit; nobody who uses Unveil
has to run it.
"""
import argparse
import math
import os
import random
import re
import shutil
import struct
import sys
import tempfile
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import record  # noqa: E402
import scene  # noqa: E402
from record import words  # noqa: E402  (record.py also makes checks/ importable)
from scene import CORAL, GREEN, GREY, INK, LINE, PAPER, ROSE, SAND, WHITE  # noqa: E402
from scene import box, mix, oval, ramp, smooth, spring, stroke  # noqa: E402
import demo  # noqa: E402
import scan  # noqa: E402

WIDTH, HEIGHT = 1600, 900         # the drawing; the files are sized in make()
FPS, GIF_FPS = scene.FPS, 12.5

DARK_GREY = "55555A"              # small print on a pastel row


def at(beats, since=0):
    """Seconds, this many beats after since. A beat is 12 frames (125 a minute), so cuts and notes share frames."""
    return round(since * FPS + beats * 12) / FPS


# When each scene starts. The last one stays until the end.
MADE, DOUBT, NAME, CHECK, TIDY, ZERO, GO, START, SECONDS = map(at, (0, 6, 13, 16.5, 25.5, 32.5, 38, 44, 54))
WANT = at(2.75)                   # the second line of the opening
WORRY, WORRY_GAP = at(1.25, DOUBT), at(2.75)
# Each run starts slow and speeds up, and its last one lands on a full beat.
FOUND = [at(b, CHECK) for b in (1, 2, 2.75, 3.25, 3.75, 4)]
TICK = [at(b, TIDY) for b in (1.75, 2.75, 3.5, 4)]
DROP = [at(b, ZERO) for b in (0.75, 1.5, 2, 2.5, 2.75, 3)]      # six, five, four ... zero
COUNTED = DROP[-1]
PRESS, LAND = at(2, GO), at(3, GO)
STAMP = LAND - 0.16               # it starts falling here and hits the page at LAND
RISE, LEAVE = 0.36, 0.2           # how long things take to come in and to go

TEXT = {
    "en": {
        "made": ("You built something.", "Now you want to share it."),
        "doubt": "Then you hesitate.",
        "worries": ("What if a key is still in there?", "What if it shows my name?"),
        "button": "Publish",
        "name": "A look before you publish.",
        "check": "What would have gone out with it", "found": "found",
        "real": "Real results from a made-up app with fake keys",
        "tidy": "Sort it out, one by one.",
        "steps": ("Keys move out of the code", "Private notes stay on your computer",
                  "A license goes in", "The history starts fresh"),
        "decide": "Your AI asks. You decide.",
        "zero": "The clean copy, checked again.",
        "go": "Now share it, with a lighter heart.",
        "start": "Start with one sentence.",
        "paste": "Paste this into your AI coding tool.",
        "prompt": ("Help me get started with Unveil. Read",
                   "https://github.com/breaktheready/unveil/blob/main/guides/SETUP.md",
                   "and follow it."),
    },
    "ko": {
        "made": ("드디어 만들었어요.", "이제 보여 주고 싶어요."),
        "doubt": "그런데, 손이 멈춰요.",
        "worries": ("키가 남아 있으면 어떡하지?", "내 이름이 보이면 어떡하지?"),
        "button": "공개하기",
        "name": "올리기 전에, 먼저 살펴봐요.",
        "check": "그대로 올렸다면 같이 나갔을 것들", "found": "찾은 것",
        "real": "가짜 키를 넣은 연습용 앱을 실제로 점검한 결과예요",
        "tidy": "하나씩, 같이 정리해요.",
        "steps": ("키는 코드 밖으로", "혼자 볼 메모는 내 컴퓨터에만", "라이선스도 챙기고", "기록은 새로 시작"),
        "decide": "AI가 묻고, 결정은 내가 해요.",
        "zero": "깨끗한 사본을 다시 확인했어요.",
        "go": "이제, 마음 편히 공개해요.",
        "start": "시작은 한 문장이면 돼요.",
        "paste": "쓰던 AI 코딩 도구에 그대로 붙여 넣으세요.",
        "prompt": ("Unveil 시작하게 도와줘.",
                   "https://github.com/breaktheready/unveil/blob/main/guides/SETUP.md",
                   "를 읽고 그대로 진행해 줘."),
    },
}


def look(lang):
    """Run the real demo. Returns (rows to draw, how many are left in the clean copy)."""
    folder = tempfile.mkdtemp(prefix="unveil-film-")
    try:
        before, after, _ = demo.walk(folder, lang)
    finally:
        scan.remove_tree(folder)
    rows = []
    for f in before:
        shown = re.sub(r"…\((\d+) chars\)$", "…(\\1자)", f["match"]) if lang == "ko" else f["match"]
        old = "  " + words.say(lang, "old_version") if f["where"] != "files" else ""
        rows.append((words.what(lang, f["what"]), scan.place(f) + old, shown, ROSE if scan.is_urgent(f) else SAND))
    return rows, len(after)


def ease(p):
    """Quick at first, then settling."""
    return 1 - (1 - p) ** 3


def jolt(t, when, seconds):
    """1 at the moment something lands, dying away to 0. 0 before it."""
    return (1 - ramp(t, when, when + seconds)) ** 2 if t >= when else 0.0


class Camera(scene.Frame):
    """A frame whose whole picture can be sized around its middle and moved sideways."""

    def __init__(self, line_height, zoom=1.0, shift=0.0):
        super().__init__(line_height)
        self.zoom, self.shift = zoom, shift
        self.at()

    def at(self, x=0.0, y=0.0, size=1.0, turn=0.0, solid=1.0):
        super().at(WIDTH / 2 + (x - WIDTH / 2) * self.zoom + self.shift,
                   HEIGHT / 2 + (y - HEIGHT / 2) * self.zoom, size * self.zoom, turn, solid)


def camera(t, line_height):
    """Scenes take turns: one glides in from the side, the next comes a little closer. Still in between."""
    cuts = (MADE, DOUBT, NAME, CHECK, TIDY, ZERO, GO, START, SECONDS)
    n = max(i for i in range(len(cuts) - 1) if t >= cuts[i])
    coming = 1 - ease(ramp(t, cuts[n], cuts[n] + RISE)) if n else 0.0       # the first frame is already in place
    going = ramp(t, cuts[n + 1] - LEAVE, cuts[n + 1]) ** 2 if cuts[n + 1] < SECONDS else 0.0
    if cuts[n] in (DOUBT, CHECK, TIDY, START):
        return Camera(line_height, 1 + 0.04 * going, 64 * coming)
    return Camera(line_height, 1 - 0.08 * coming + 0.04 * going + 0.02 * jolt(t, LAND, 0.32) * (cuts[n] == GO))


def said(f, t, start, end, x, y, em, tone, text, side=5, weight=700, rise=18):
    """Words that rise in and fade out."""
    p, gone = ease(ramp(t, start, start + RISE)), ramp(t, end - LEAVE, end)
    f.at(solid=p * (1 - gone))
    f.write(x, y + rise * (1 - p) - 10 * gone, em, tone, text, side, weight)
    f.at()


def shown(t, start, end):
    """How visible a scene's shapes are."""
    return ease(ramp(t, start, start + RISE)) * (1 - ramp(t, end - LEAVE, end))


def ripple(f, t, when, x, y, start, end, solid, seconds=0.6):
    """One thin green ring, spreading and fading."""
    p = ramp(t, when, when + seconds)
    if 0 < p < 1:
        r = start + (end - start) * ease(p)
        inner = r - 9 * (1 - p) - 1
        f.at(x, y, 1, 0, solid * (1 - p))
        f.fill(GREEN, scene.arc(0, 0, r, r, 0, 360, 96) + scene.arc(0, 0, inner, inner, 360, 0, 96))
        f.at()


def card(f, x, y, w, h, solid):
    f.at(solid=solid)
    f.fill(INK, box(x, y + 14, w, h, 32), solid=0.10, blur=18)
    f.fill(LINE, box(x - 1.5, y - 1.5, w + 3, h + 3, 33))
    f.fill(WHITE, box(x, y, w, h, 32))
    f.at()


def tick(f, x, y, size, solid):
    f.at(x, y, size, 0, solid)
    f.fill(GREEN, oval(0, 0, 28))
    f.fill(WHITE, stroke(-12, 1, -4, 10, 6), stroke(-4, 10, 13, -9, 6))
    f.at()


def button(f, y, label, done, size, solid):
    """Ink, turning green as done goes from 0 to 1. The label stays the same."""
    f.at(WIDTH / 2, y, size, 0, solid)
    f.fill(mix(INK, GREEN, done), box(-170, -56, 340, 112, 56))
    f.write(0, -2, 52, mix(WHITE, INK, done), label, weight=700)
    f.at()


def found_by(t, rows):
    """How many findings are on the card at this moment."""
    return sum(t >= FOUND[n] for n in range(len(rows)))


def left_at(t, rows, left):
    """The big number in the zero scene."""
    return round(len(rows) + (left - len(rows)) * sum(t >= drop for drop in DROP) / len(DROP))


def draw(t, lang, line_height, rows, left):
    say, f, mid = TEXT[lang], camera(t, line_height), WIDTH / 2

    if t < DOUBT:
        # Already there on the first frame: a player that isn't playing shows that one.
        said(f, t, MADE - 1, WANT, mid, 440, 120, INK, say["made"][0])
        said(f, t, WANT, DOUBT, mid, 440, 120, INK, say["made"][1])

    elif t < NAME:
        said(f, t, DOUBT, NAME, mid, 230, 104, INK, say["doubt"])
        solid = shown(t, DOUBT + 0.1, NAME)
        button(f, 500, say["button"], 0, 1, solid)
        for n, worry in enumerate(say["worries"]):
            start = WORRY + WORRY_GAP * n
            said(f, t, start, min(start + WORRY_GAP, NAME), mid, 720, 56, GREY, worry, weight=500)
        # The pointer comes close, waits, and backs away without pressing.
        near = smooth(ramp(t, DOUBT + 0.2, DOUBT + 0.8)) - 0.3 * smooth(ramp(t, DOUBT + at(4), DOUBT + at(5.5)))
        if solid > 0.5:
            scene.pointer(f, 1240 - 330 * near, 760 - 230 * near + 3 * math.sin(7 * t), 1.25)

    elif t < CHECK:
        said(f, t, NAME, CHECK, mid, 390, 220, INK, "Unveil", weight=800)
        said(f, t, NAME + 0.12, CHECK, mid, 570, 60, GREY, say["name"], weight=500)

    elif t < TIDY:
        solid, count = shown(t, CHECK, TIDY), found_by(t, rows)
        said(f, t, CHECK, TIDY, mid, 82, 60, INK, say["check"])
        # Each one hits a little harder than the one before.
        hit = (0.08 + 0.02 * count) * jolt(t, FOUND[count - 1], 0.3) if count else 0
        f.at(300, 420, 1 + hit, 0, solid)
        f.write(0, 0, 340, CORAL if count else LINE, str(count), weight=800)
        f.at(solid=solid)
        f.write(300, 640, 46, GREY, say["found"], weight=500)
        card(f, 560, 160, 960, 620, solid)
        for n, (what, place, match, tone) in enumerate(rows):
            start, y = FOUND[n], 224 + 98 * n
            p = ease(ramp(t, start - 1 / FPS, start + 0.2))
            f.at(22 * (1 - p), solid=solid * p)
            f.fill(tone, box(584, y - 44, 912, 88, 20))
            f.write(616, y - 19, 36, INK, what, 4, 700)
            f.write(616, y + 23, 28, DARK_GREY, place, 4, 500)
            f.write(1464, y, 32, INK, match, 6, 700)
            f.at()
        said(f, t, CHECK + 0.2, TIDY, mid, 846, 30, GREY, say["real"], weight=500)

    elif t < ZERO:
        said(f, t, TIDY, ZERO, mid, 150, 88, INK, say["tidy"])
        solid = shown(t, TIDY + 0.1, ZERO)
        for n, step in enumerate(say["steps"]):
            y, done = 318 + 104 * n, TICK[n]
            f.at(solid=solid)
            f.fill(LINE, oval(416, y, 28))
            f.fill(PAPER, oval(416, y, 24.5))
            tick(f, 416, y, spring(ramp(t, done - 1 / FPS, done + 0.2)), solid)
            f.at(10 * jolt(t, done, 0.3), solid=solid)
            f.write(476, y - 2, 56, mix(GREY, INK, ramp(t, done - 1 / FPS, done + 0.12)), step, 4, 700)
            f.at()
        said(f, t, TICK[-1] + 0.12, ZERO, mid, 780, 46, GREY, say["decide"], weight=500)

    elif t < GO:
        now, solid = left_at(t, rows, left), shown(t, ZERO, GO)
        if not left:
            ripple(f, t, COUNTED, mid, 380, 230, 330, 0.45 * solid)
        hit = max([0.0] + [0.08 * jolt(t, drop, 0.2) for drop in DROP[:-1]] + [0.18 * jolt(t, COUNTED, 0.4)])
        f.at(mid, 380, 1 + hit, 0, solid)
        f.write(0, 0, 480, CORAL if now else GREEN, str(now), weight=800)
        f.at()
        if not left:
            tick(f, mid + 190, 560, 1.7 * spring(ramp(t, COUNTED, COUNTED + 0.28)), solid)
        said(f, t, ZERO + 0.1, GO, mid, 740, 64, INK, say["zero"])

    elif t < START:
        solid = shown(t, GO, START)
        # Where the stamp hits: two rings behind it, a short bounce, and the button gives a little.
        for late, reach, strong in ((0, 385, 0.5), (0.12, 320, 0.3)):
            ripple(f, t, LAND + late, mid, 710, 240, reach, strong * solid, 0.7)
        said(f, t, GO, START, mid, 270, 88, INK, say["go"])
        size = 1 - 0.09 * math.sin(math.pi * ramp(t, PRESS - 0.08, PRESS + 0.16))
        button(f, 510 - 8 * jolt(t, LAND, 0.3), say["button"], ramp(t, PRESS, PRESS + 0.12), size, solid)
        p, after = ramp(t, STAMP, LAND), ramp(t, LAND, LAND + 0.4)
        bounce = 0.08 * math.sin(2 * math.pi * after) * (1 - after) ** 2
        scene.stamp(f, mid, 710, p, 1.35 * (1 + 0.45 * (1 - p) - bounce), -5, solid)
        if solid > 0.5:
            near = smooth(ramp(t, GO + 0.15, PRESS - 0.08))
            scene.pointer(f, 1240 - 330 * near, 760 - 235 * near, 1.25 * size)

    else:
        said(f, t, START, SECONDS + 1, mid, 150, 88, INK, say["start"])
        said(f, t, START + 0.1, SECONDS + 1, mid, 256, 44, GREY, say["paste"], weight=500)
        card(f, 130, 340, 1340, 300, shown(t, START + 0.1, SECONDS + 1))
        for n, (part, em) in enumerate(zip(say["prompt"], (46, 35, 46))):
            said(f, t, START + at(0.5 + 0.5 * n), SECONDS + 1, 184, 410 + 80 * n, em, INK, part, side=4)
        said(f, t, START + at(2), SECONDS + 1, mid, 738, 64, INK, "Unveil", weight=800)
        said(f, t, START + at(2), SECONDS + 1, mid, 806, 36, GREY, "github.com/breaktheready/unveil", weight=500)
    return f.items


def subtitles(lang, font, line_height, rows, left):
    return scene.as_file(lambda t: draw(t, lang, line_height, rows, left), SECONDS, WIDTH, HEIGHT, font)


def score(path):
    """A small score, synthesized so the film needs no recording.

    Piano and pads to begin with, and a heartbeat while the hand hesitates. A
    soft beat and bass come in with the findings, tighten while things get
    tidied, and climb through the countdown. Then a breath, a click on Publish,
    and the stamp lands with a low thump and a chord.
    """
    rate = 48000
    left, right = [0.0] * int(rate * SECONDS), [0.0] * int(rate * SECONDS)

    def hz(midi):
        return 440.0 * 2 ** ((midi - 69) / 12)

    def put(at, seconds, shape, pan=0.0):
        start, count = int(at * rate), int(seconds * rate)
        for i in range(count):
            if 0 <= start + i < len(left):
                value = shape(i / rate)
                left[start + i] += value * (1 - 0.35 * pan)
                right[start + i] += value * (1 + 0.35 * pan)

    def piano(at, midi, gain=0.16, pan=0.0, ring=2.6):
        f = hz(midi)
        put(at, ring, lambda t: gain * (1 - math.exp(-t / 0.004)) * math.exp(-t / 0.85) * (
            math.sin(2 * math.pi * f * t) + 0.42 * math.sin(4 * math.pi * f * t) * math.exp(-t / 0.35)
            + 0.16 * math.sin(6 * math.pi * f * t) * math.exp(-t / 0.18)), pan)

    def pad(at, midis, seconds, gain=0.028):
        for midi in midis:
            f = hz(midi)
            put(at, seconds, lambda t, f=f: gain * math.sin(math.pi * min(t / seconds, 1)) ** 1.5 * (
                math.sin(2 * math.pi * f * t) + 0.3 * math.sin(4 * math.pi * f * t)))

    def blip(at, midi, gain, seconds=0.22):
        f = hz(midi)
        put(at, seconds, lambda t: gain * math.exp(-t / 0.055) * math.sin(2 * math.pi * f * t))

    hiss = random.Random(7)                                  # the same noise every time

    def noise(at_, gain, fade):
        last = 0.0

        def shape(t):
            nonlocal last
            now = hiss.uniform(-1, 1)
            value, last = now - last, now                    # without the low rumble
            return gain * math.exp(-t / fade) * value
        put(at_, fade * 6, shape)

    def kick(at_, gain, low=48, fade=0.11):
        """A soft thump that drops in pitch."""
        put(at_, fade * 6, lambda t: gain * (1 - math.exp(-t / 0.002)) * math.exp(-t / fade) * math.sin(
            2 * math.pi * (low * t + 2.6 * (1 - math.exp(-t / 0.03)))))

    def bass(at_, midi, gain):
        f = hz(midi)
        put(at_, 0.3, lambda t: gain * (1 - math.exp(-t / 0.004)) * math.exp(-t / 0.1) * (
            math.sin(2 * math.pi * f * t) + 0.5 * math.sin(4 * math.pi * f * t)
            + 0.2 * math.sin(6 * math.pi * f * t)))

    def beat(start, beats, root, gain):
        """A thump on every beat, bass on the halves, a brush of noise in between."""
        for n in range(int(beats * 2)):
            when = start + at(n / 2)
            bass(when, root + (12 if n % 4 == 3 else 0), gain * (0.5 if n % 2 else 0.65))
            if n % 2:
                noise(when, gain * 0.16, 0.018)
            else:
                kick(when, gain * 1.2)

    # Warm opening, one note a beat.
    pad(0, (48, 55, 59, 64), DOUBT + 0.3)                    # C major 7
    for n, midi in enumerate((72, 76, 79, 76, 79, 84)):
        piano(at(n), midi, 0.10 + 0.008 * n, pan=-0.3 if n % 2 else 0.3, ring=1.8)
    # The hand hesitates: hardly any harmony, and a heartbeat.
    pad(DOUBT, (45, 52, 57, 60), NAME - DOUBT + 0.2, 0.024)  # A minor
    piano(DOUBT, 69, 0.10, pan=-0.2)
    for n in (1, 3, 5):
        kick(DOUBT + at(n), 0.20)
        kick(DOUBT + at(n + 0.5), 0.12)
    piano(DOUBT + at(4), 67, 0.08, pan=0.2)                  # it backs away
    # The name arrives on a lift.
    pad(NAME, (41, 48, 53, 57), CHECK - NAME + 0.3)          # F major
    kick(NAME, 0.20)
    piano(NAME, 77, 0.15)
    piano(NAME + at(0.5), 72, 0.10, pan=-0.3)
    piano(NAME + at(1), 81, 0.11, pan=0.3)
    # The beat starts. Findings land as muted ticks, each a step higher, not alarms.
    pad(CHECK, (43, 50, 55, 59), TIDY - CHECK + 0.2, 0.022)  # G, held under the list
    beat(CHECK, 9, 43, 0.17)
    for when, midi in zip(FOUND, (79, 81, 83, 86, 88, 91)):
        blip(when, midi, 0.07, 0.2)
        piano(when, midi - 12, 0.05, ring=0.8)
    # Tidying: one check per step, harmony warming back up.
    pad(TIDY, (41, 48, 53, 57), ZERO - TIDY + 0.2)
    beat(TIDY, 7, 41, 0.20)
    for n, (when, midi) in enumerate(zip(TICK, (72, 77, 81, 84))):
        piano(when, midi, 0.11, pan=-0.4 + 0.27 * n, ring=1.6)
        blip(when, midi + 12, 0.035, 0.3)
    # Six to zero: the bass climbs, a rising tone swells, and it all stops for one clear note.
    pad(ZERO, (43, 50, 53, 59), COUNTED - ZERO + 0.1, 0.03)  # G7, leaning forward
    climb = COUNTED - ZERO
    put(ZERO, climb, lambda t: 0.055 * (t / climb) ** 2 * min(1, (climb - t) / 0.02) * math.sin(
        2 * math.pi * (196 * t + 98 * t * t / climb)))
    kick(ZERO, 0.24)
    for n, when in enumerate(DROP[:-1]):
        kick(when, 0.16 + 0.02 * n)
        bass(when, 43 + 2 * n, 0.12)
        noise(when, 0.03 + 0.008 * n, 0.03)
        blip(when, 79 + 2 * n, 0.06, 0.2)
    pad(COUNTED, (48, 55, 60, 64), GO - COUNTED + 0.3, 0.034)
    kick(COUNTED, 0.32, 44, 0.18)
    for midi in (72, 79, 84):
        piano(COUNTED, midi, 0.11)
    blip(COUNTED, 96, 0.04, 0.5)
    # Publish: two beats up to the click, half a breath, then the stamp.
    pad(GO, (41, 48, 53, 57), LAND - GO + 0.1, 0.026)
    for n in range(4):
        kick(GO + at(n / 2), 0.14 + 0.03 * n)
        bass(GO + at(n / 2), 41 + (0, 0, 2, 2)[n], 0.11)
    noise(PRESS, 0.20, 0.012)
    kick(LAND, 0.62, 41, 0.24)
    noise(LAND, 0.20, 0.035)
    pad(LAND, (48, 55, 60, 64), START - LAND + 0.4, 0.036)
    for n, midi in enumerate((60, 67, 72, 76, 79, 84)):
        piano(LAND + 0.025 * n, midi, 0.13, pan=-0.35 + 0.14 * n, ring=3.2)
    # Start card: a light pulse carries on under the words, then the opening chord rings out.
    pad(START, (48, 55, 59, 64), SECONDS - START, 0.034)
    beat(START, 4, 48, 0.10)
    for n, midi in ((0, 72), (1, 76), (2, 79), (4, 84)):
        piano(START + at(n), midi, 0.12, pan=-0.2 + 0.1 * n, ring=SECONDS - START - at(n))

    peak = max(max(map(abs, left)), max(map(abs, right)), 1e-9)

    def level(value):
        """Round off the loudest hits, so the stamp doesn't make everything else sound small."""
        return int(0.72 * math.tanh(1.2 * value / peak) / math.tanh(1.2) * 32767)

    frames = b"".join(struct.pack("<hh", level(a), level(b)) for a, b in zip(left, right))
    with wave.open(path, "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(frames)
    return path


def make(lang, out, font):
    base = os.path.join(out, "film-" + lang)
    canvas = "color=c=0x%s:s=%%s:r=%d:d=%g,format=rgb24,ass=film.ass" % (PAPER, FPS, SECONDS)
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "film.ass"), "w", encoding="utf-8") as f:
            f.write(subtitles(lang, *font, *look(lang)))
        score(os.path.join(folder, "film.wav"))
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas % "1920x1080",
                      "-i", os.path.join(folder, "film.wav"), "-vf",
                      "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                      "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                      "-color_primaries", "bt709", "-color_trc", "bt709",
                      "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
                      "-movflags", "+faststart", "-shortest", base + ".mp4")
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas % "960x540", "-vf",
                      "fps=%g,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none:"
                      "diff_mode=rectangle" % GIF_FPS, "-loop", "0", base + ".gif")
    record.wrap(base + ".gif")
    return [base + end for end in (".mp4", ".gif", ".svg")]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Draw the launch film as a video and a GIF.")
    ap.add_argument("--lang", choices=words.LANGS, help="only this language (default: both)")
    ap.add_argument("--out", default=HERE, help="where the files go (default: docs/demo)")
    args = ap.parse_args(argv)
    if not shutil.which("ffmpeg"):
        print("I need ffmpeg to make the video, and it isn't installed.", file=sys.stderr)
        return 2
    font = scene.find_font()
    if not font:
        print("I couldn't find a Korean font. On Ubuntu: sudo apt install fonts-noto-cjk", file=sys.stderr)
        return 2
    for lang in [args.lang] if args.lang else words.LANGS:
        for path in make(lang, os.path.abspath(args.out), font):
            print("%s  %d KB" % (os.path.relpath(path), os.path.getsize(path) // 1024))
    print("Font: %s. Watch each one once before you post it." % font[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
