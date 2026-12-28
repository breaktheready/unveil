#!/usr/bin/env python3
"""Draw the launch scene: a folder about to go public, six risks popping out, then none.

    python3 docs/demo/scene.py              # Korean and English
    python3 docs/demo/scene.py --lang ko

Writes scene-<lang>.png, scene-<lang>.gif and scene-<lang>.mp4 next to this file.

It's a drawing, not a recording. The numbers and the six labels stand for what
checks/demo.py finds in its made-up app; tests/test_scene.py checks the count.
Every frame is drawn as shapes in a subtitle file, the way record.py draws its
letters. Mac or Linux. Needs ffmpeg (with libass) and a Korean font. This isn't
part of the kit; nobody who uses Unveil has to run it.
"""
import argparse
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import record  # noqa: E402
from record import words  # noqa: E402

WIDTH, HEIGHT = 1200, 630
SECONDS, FPS = 6.0, 25            # 25 a second: subtitle times are whole hundredths
GIF_FPS = 12.5

# Fonts that know Korean, best first, with the height of a line in letters.
FONTS = (("Noto Sans CJK KR", 1.448), ("Noto Sans KR", 1.448), ("Pretendard", 1.193),
         ("Apple SD Gothic Neo", 1.2), ("NanumGothic", 1.15), ("Noto Sans Mono CJK KR", 1.448))

# The colors, here and in film.py. Only two are vivid: CORAL is for the number of risks,
# GREEN for the safe number, the check marks and the finished button. Never both in one
# panel here, or in one frame of the film. Everything else is ink, paper or a pastel.
PAPER, WHITE, INK, GREY, LINE = "FAF8F5", "FFFFFF", "1D1D1F", "6E6E73", "E3DED6"
CORAL, GREEN = "FF4D42", "12B76A"
ROSE, MINT, SAND = "FFE4E0", "DFF6E9", "FFF1D6"
FOLDER, FOLDER_BACK = "FFE3A6", "F5CC80"
SIGNATURE = "Unveiled"            # what the stamp says; its check mark is drawn

TEXT = {
    "en": {"title": "Ready to make it public?", "before": "Shared as it is", "after": "After Unveil",
           "found": "risks found", "button": "Publish",
           "chips": ("API key", "sk-…", "Old key", "Settings", "Server IP", "My name")},
    "ko": {"title": "이대로 공개해도 괜찮을까?", "before": "그대로 공개", "after": "Unveil로 정리한 뒤",
           "found": "찾은 위험", "button": "공개하기",
           "chips": ("API 키", "sk-…", "지운 키", "설정 파일", "서버 주소", "내 이름")},
}
ICONS = ("key", "key", "key", "page", "house", "person")
# Where each chip sits in its panel: middle x, middle y, tilt.
PLACES = ((106, 128, -5), (444, 122, 5), (118, 222, 3), (430, 216, -4), (106, 316, -3), (444, 312, 4))
CHIP_WIDTH, CHIP_HEIGHT = 184, 54

PANEL_Y, PANEL_W, PANEL_H = 108, 550, 496
LEFT_X, RIGHT_X = 30, 620

# The story, in seconds. It starts and ends on the finished picture, so a player that
# only shows the first frame still tells all of it.
RESET, POINT, PRESS, POP, POP_GAP, COPY, SWEEP, SWEPT = 0.9, 1.2, 1.8, 1.9, 0.2, 3.2, 3.95, 4.7
DONE, STAMP = SWEPT + 0.15, SWEPT + 0.35     # the button turns green, then the stamp lands


def ramp(t, start, end):
    return max(0.0, min(1.0, (t - start) / (end - start)))


def smooth(p):
    return p * p * (3 - 2 * p)


def spring(p):
    """0 to 1, going a little past 1 on the way."""
    return 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2 if p > 0 else 0.0


def mix(a, b, p):
    return "".join("%02X" % round(int(a[i:i + 2], 16) * (1 - p) + int(b[i:i + 2], 16) * p) for i in (0, 2, 4))


# --- shapes: lists of (x, y) points ---

def arc(x, y, rx, ry, start, end, steps):
    return [(x + rx * math.cos(math.radians(start + (end - start) * i / steps)),
             y + ry * math.sin(math.radians(start + (end - start) * i / steps))) for i in range(steps + 1)]


def oval(x, y, rx, ry=None):
    return arc(x, y, rx, ry or rx, 0, 360, 48)


def box(x, y, w, h, r):
    return (arc(x + w - r, y + r, r, r, -90, 0, 10) + arc(x + w - r, y + h - r, r, r, 0, 90, 10)
            + arc(x + r, y + h - r, r, r, 90, 180, 10) + arc(x + r, y + r, r, r, 180, 270, 10))


def stroke(x1, y1, x2, y2, wide):
    """A line with round ends."""
    angle = math.degrees(math.atan2(y2 - y1, x2 - x1))
    return (arc(x1, y1, wide / 2, wide / 2, angle + 90, angle + 270, 10)
            + arc(x2, y2, wide / 2, wide / 2, angle - 90, angle + 90, 10))


def cut(points, side):
    """The part of a convex shape where side(x, y) is at least 0."""
    kept = []
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        a, b = side(ax, ay), side(bx, by)
        if a >= 0:
            kept.append((ax, ay))
        if (a >= 0) != (b >= 0):
            p = a / (a - b)
            kept.append((ax + (bx - ax) * p, ay + (by - ay) * p))
    return kept


class Frame:
    """One picture, as a list of subtitle lines from back to front."""

    def __init__(self, line_height):
        self.items, self.line_height = [], line_height
        self.x = self.y = self.turn = 0.0
        self.size = self.solid = 1.0

    def at(self, x=0.0, y=0.0, size=1.0, turn=0.0, solid=1.0):
        """What's drawn next is moved here, sized, turned and faded."""
        self.x, self.y, self.size, self.turn, self.solid = x, y, size, turn, solid

    def place(self, x, y):
        c, s = math.cos(math.radians(self.turn)), math.sin(math.radians(self.turn))
        return self.x + self.size * (x * c - y * s), self.y + self.size * (x * s + y * c)

    def fill(self, tone, *shapes, **more):
        solid = self.solid * more.get("solid", 1.0)
        if self.size < 0.02 or solid < 0.01:
            return
        for points in shapes:
            if len(points) < 3:
                continue
            points = [self.place(x, y) for x, y in points]
            left, top = min(x for x, _ in points), min(y for _, y in points)
            # Eighths of a pixel, counted from the shape's own corner.
            path = ["%d %d" % (round((x - left) * 8), round((y - top) * 8)) for x, y in points]
            self.items.append("{\\an7\\pos(%.2f,%.2f)\\c%s&\\alpha&H%02X&\\blur%g\\p4}m %s l %s" % (
                left, top, record.color(tone), round(255 * (1 - solid)), more.get("blur", 0),
                path[0], " ".join(path[1:])))

    def write(self, x, y, em, tone, text, side=5, weight=1):
        if self.size < 0.02 or self.solid < 0.01:
            return
        x, y = self.place(x, y)
        self.items.append("{\\an%d\\pos(%.2f,%.2f)\\fs%.1f\\fscx%.1f\\fscy%.1f\\frz%.2f\\b%d\\c%s&\\alpha&H%02X&}%s" % (
            side, x, y, em * self.line_height, self.size * 100, self.size * 100, -self.turn, weight,
            record.color(tone), round(255 * (1 - self.solid)), record.escaped(text)))


# --- things in the scene ---

def icon(f, name, x, tone):
    if name == "key":
        f.fill(tone, oval(x - 6, 0, 8.5), stroke(x, 0, x + 14, 0, 5), stroke(x + 12, 0, x + 12, 7, 4.5),
               stroke(x + 5, 0, x + 5, 6, 4.5))
        f.fill(WHITE, oval(x - 6, 0, 3.5))
    elif name == "page":
        f.fill(tone, box(x - 10, -13, 20, 26, 3))
        f.fill(WHITE, *[stroke(x - 5, y, x + 5, y, 2.6) for y in (-6, 0, 6)])
    elif name == "house":
        f.fill(tone, [(x - 15, 0), (x, -14), (x + 15, 0)], box(x - 10, -3, 20, 16, 2))
        f.fill(WHITE, box(x - 3, 4, 6, 9, 1))
    else:
        f.fill(tone, oval(x, -6, 6.5), cut(oval(x, 13, 12, 11), lambda _, y: 13 - y))


def chip(f, n, label, x, y, size, turn, solid):
    w, h = CHIP_WIDTH, CHIP_HEIGHT
    f.at(x, y, size, turn, solid)
    f.fill(INK, box(-w / 2, -h / 2 + 6, w, h, h / 2), solid=0.18, blur=6)
    f.fill(WHITE, box(-w / 2 - 4, -h / 2 - 4, w + 8, h + 8, h / 2 + 4))
    f.fill(ROSE, box(-w / 2, -h / 2, w, h, h / 2))
    f.fill(WHITE, oval(-w / 2 + 28, 0, 21))
    icon(f, ICONS[n], -w / 2 + 28, INK)
    f.write(20, -1, 25, INK, label)
    f.at()


def folder(f, x, y, number, tone, caption, pulse):
    """The folder, with the number of findings on its label."""
    f.at(x, y)
    f.fill(INK, box(-150, -96, 300, 226, 22), solid=0.12, blur=12)
    f.fill(FOLDER_BACK, box(-145, -122, 130, 70, 18), box(-145, -98, 290, 200, 20))
    f.fill(FOLDER, box(-145, -76, 290, 200, 20))
    f.fill(WHITE, box(-88, -84, 176, 194, 16))
    f.write(0, 84, 22, GREY, caption)
    f.at(x, y - 14, pulse)
    f.write(0, -6, 176, tone, number, weight=900)
    f.at()


def globe(f, x, tone, back):
    f.fill(tone, oval(x, 0, 16))
    f.fill(back, oval(x, 0, 13))
    f.fill(tone, oval(x, 0, 7.5, 14))
    f.fill(back, oval(x, 0, 5, 12))
    f.fill(tone, stroke(x - 14, 0, x + 14, 0, 2.6), stroke(x, -14, x, 14, 2.6))


def button(f, x, y, label, done, size):
    """Ink, turning green as done goes from 0 to 1. The words turn dark: white is hard to read on this green."""
    tone, words_tone = mix(INK, GREEN, done), mix(WHITE, INK, done)
    f.at(x, y, size)
    f.fill(INK, box(-132, -28, 264, 68, 34), solid=0.18, blur=6)
    f.fill(tone, box(-132, -34, 264, 68, 34))
    globe(f, -78, words_tone, tone)
    f.write(22, -1, 32, words_tone, label)
    f.at()


def stamp(f, x, y, p, size, turn, solid=1.0):
    """'Unveiled' and a check mark, coming down on the page as p goes from 0 to 1."""
    if p <= 0:
        return
    f.at(x, y, size * (1.7 - 0.7 * p * p), turn, solid * min(1.0, 2 * p))
    f.fill(INK, box(-180, -42, 360, 96, 20), solid=0.14, blur=6)
    f.fill(GREEN, box(-180, -48, 360, 96, 20))
    f.fill(WHITE, box(-173, -41, 346, 82, 14))
    f.write(-26, -2, 60, INK, SIGNATURE, weight=800)
    f.fill(GREEN, stroke(116, 2, 127, 14, 10), stroke(127, 14, 148, -13, 10))
    f.at()


def eyes(f, x, y, open_, look):
    """Somebody out there, watching."""
    if open_ <= 0:
        return
    f.at(x, y)
    for side in (-23, 23):
        f.fill(INK, oval(side, 0, 24, max(3, 25 * open_)))
        f.fill(WHITE, oval(side, 0, 20, max(0.1, 21 * open_)))
        f.fill(INK, oval(side + look, -7 * open_, 9.5, max(0.1, 10 * open_)))
    f.at()


def pointer(f, x, y, size):
    shape = [(0, 0), (0, 47), (11, 37), (19, 55), (28, 51), (20, 33), (35, 33)]
    f.at(x, y, size)
    f.fill(INK, [(a + 2, b + 6) for a, b in shape], solid=0.25, blur=4)
    f.fill(INK, *[stroke(a, b, c, d, 9) for (a, b), (c, d) in zip(shape, shape[1:] + shape[:1])])
    # In two pieces, since the arrow and its tail together aren't one simple outline.
    f.fill(WHITE, [shape[0], shape[1], shape[2], shape[5], shape[6]], [shape[2], shape[3], shape[4], shape[5]])
    f.at()


def check(f, x, y, size):
    f.at(x, y, size)
    f.fill(INK, oval(0, 6, 46), solid=0.18, blur=6)
    f.fill(WHITE, oval(0, 0, 48))
    f.fill(GREEN, oval(0, 0, 42))
    f.fill(WHITE, stroke(-19, 1, -6, 15, 11), stroke(-6, 15, 19, -13, 11))
    f.at()


# --- the story ---

def pop_time(n):
    return POP + POP_GAP * n


def edge(t):
    """Where the sweeping light is, at the top of the right panel."""
    return RIGHT_X - 60 + (PANEL_W + 160) * smooth(ramp(t, SWEEP, SWEPT))


def ahead(t, x, y):
    """How far (x, y) still is from the light; below zero once it has passed. The light leans."""
    return x - edge(t) + (y - PANEL_Y) * 0.16


def swept_at(n):
    """When the light reaches chip n on the right."""
    x, y, _ = PLACES[n]
    t = SWEEP
    while ahead(t, RIGHT_X + x, PANEL_Y + y) > 0:
        t += 0.01
    return t


def counts(t):
    """The number on each folder at this moment. None: nobody has looked yet."""
    if t < RESET:
        return 6, 0
    if t < POP:
        return None, None
    left = sum(t >= pop_time(n) for n in range(6))
    if t < COPY + 0.45:
        return left, None
    return left, sum(t < swept_at(n) for n in range(6))


def draw(t, lang, line_height):
    say, f = TEXT[lang], Frame(line_height)
    left, right = counts(t)
    gone = smooth(ramp(t, RESET, RESET + 0.25)) if t < POP else 0.0  # the picture folding up again
    fresh = t < POP

    f.write(WIDTH / 2, 54, 54, INK, say["title"])

    # Left: shared as it is. White, so the rose chips stand out.
    f.fill(LINE, box(LEFT_X - 1.5, PANEL_Y - 1.5, PANEL_W + 3, PANEL_H + 3, 31.5))
    f.fill(WHITE, box(LEFT_X, PANEL_Y, PANEL_W, PANEL_H, 30))
    f.write(LEFT_X + PANEL_W / 2, PANEL_Y + 42, 34, INK, say["before"])

    # Right: white too, mint behind the light.
    panel = box(RIGHT_X, PANEL_Y, PANEL_W, PANEL_H, 30)
    f.fill(LINE, box(RIGHT_X - 1.5, PANEL_Y - 1.5, PANEL_W + 3, PANEL_H + 3, 31.5))
    f.fill(mix(WHITE, MINT, 1 - gone) if fresh else MINT if t >= SWEPT else WHITE, panel)
    if SWEEP < t < SWEPT:
        f.fill(MINT, cut(panel, lambda x, y: -ahead(t, x, y)))
        f.fill(WHITE, cut(cut(panel, lambda x, y: 26 - ahead(t, x, y)), lambda x, y: ahead(t, x, y) + 60),
               solid=0.9, blur=6)
    f.write(RIGHT_X + PANEL_W / 2, PANEL_Y + 42, 34, INK, say["after"])

    def beat(times):
        return 1 + 0.16 * max([0.0] + [1 - ramp(t, at, at + 0.18) for at in times if t >= at])

    quiet = "C4BFB6"
    f_y = PANEL_Y + 214
    folder(f, LEFT_X + PANEL_W / 2, f_y, "?" if left is None else str(left),
           quiet if left is None else CORAL, say["found"], beat([pop_time(n) for n in range(6)]))
    folder(f, RIGHT_X + PANEL_W / 2, f_y, "?" if right is None else str(right),
           quiet if right is None else CORAL if right else GREEN, say["found"],
           beat([COPY + 0.45] + [swept_at(n) for n in range(6)]))

    # The publish buttons, and who is watching.
    b_y = PANEL_Y + 434
    pressed = 1 - 0.09 * math.sin(math.pi * ramp(t, PRESS - 0.05, PRESS + 0.17))
    button(f, LEFT_X + PANEL_W / 2, b_y, say["button"], 0, pressed)
    button(f, RIGHT_X + PANEL_W / 2, b_y, say["button"], 1 - gone if fresh else ramp(t, DONE, DONE + 0.15),
           1 - 0.09 * math.sin(math.pi * ramp(t, DONE - 0.05, DONE + 0.17)))
    watching = 1 - gone if fresh else smooth(ramp(t, 2.2, 2.45))
    if 5.2 < t < 5.4:
        watching = abs(math.cos(math.pi * ramp(t, 5.2, 5.4)))  # a blink
    eyes(f, LEFT_X + 84, b_y, watching, 8)
    eyes(f, LEFT_X + PANEL_W - 84, b_y, watching, -8)

    # The chips.
    for n, (x, y, turn) in enumerate(PLACES):
        p = 1 - gone if fresh else spring(ramp(t, pop_time(n), pop_time(n) + 0.3))
        near = min(1.0, max(0.0, p))
        # Out of the middle of the folder, to its place.
        chip(f, n, say["chips"][n], LEFT_X + 275 + (x - 275) * p, PANEL_Y + 214 + (y - 214) * p, p, turn * p, near)
    if not fresh:
        for n, (x, y, turn) in enumerate(PLACES):
            start = COPY + 0.03 * n
            hit = swept_at(n)
            if t < start or t >= hit + 0.28:
                continue
            p, away = smooth(ramp(t, start, start + 0.5)), ramp(t, hit, hit + 0.28)
            chip(f, n, say["chips"][n], LEFT_X + x + (RIGHT_X - LEFT_X) * p + 110 * away,
                 PANEL_Y + y - 34 * math.sin(math.pi * p) - 40 * away, 1 - 0.45 * away, turn + 28 * away, 1 - away)

    check(f, RIGHT_X + PANEL_W / 2 + 140, PANEL_Y + 118,
          1 - gone if fresh else spring(ramp(t, SWEPT - 0.1, SWEPT + 0.25)))
    # Between the number and the button, without covering the words of either.
    stamp(f, RIGHT_X + PANEL_W / 2, PANEL_Y + 358, 1.0 if fresh else ramp(t, STAMP, STAMP + 0.2),
          0.8, -4, 1 - gone if fresh else 1.0)

    # The arrow between them.
    f.at(WIDTH / 2, PANEL_Y + 214, 1 + 0.18 * math.sin(math.pi * ramp(t, COPY, COPY + 0.7)))
    f.fill(PAPER, oval(0, 0, 46))
    f.fill(INK, oval(0, 0, 37))
    f.fill(WHITE, stroke(-17, 0, 15, 0, 8), stroke(3, -13, 16, 0, 8), stroke(3, 13, 16, 0, 8))
    f.at()

    away = smooth(ramp(t, RESET, POINT)) - smooth(ramp(t, POINT, PRESS - 0.05))
    pointer(f, LEFT_X + 378 + 90 * away, b_y + 6 + 16 * away, pressed)
    return f.items


def subtitles(lang, font, line_height):
    return as_file(lambda t: draw(t, lang, line_height), SECONDS, WIDTH, HEIGHT, font)


def as_file(draw_at, seconds, width, height, font):
    """All frames as one ASS file. Anything that doesn't change stays one event."""
    # Without the matrix line, white comes out grey and the colors dull.
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % width, "PlayResY: %d" % height,
            "YCbCr Matrix: None", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: S,%s,40,%s,%s,%s,%s,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1"
            % ((font,) + (record.color(WHITE),) * 4), "", "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    events, running = [], {}
    total = round(seconds * FPS)
    for n in range(total + 1):
        now = dict(enumerate(draw_at(n / FPS))) if n < total else {}
        for layer, (since, item) in list(running.items()):
            if now.get(layer) != item:
                events.append("Dialogue: %d,%s,%s,S,,0,0,0,,%s"
                              % (layer, record.stamp(since / FPS), record.stamp(n / FPS), item))
                del running[layer]
        for layer, item in now.items():
            running.setdefault(layer, (n, item))
    return "\n".join(head + events) + "\n"


def find_font():
    """The first Korean font this computer has, as (name, line height), or None."""
    if not shutil.which("fc-match"):
        return None
    for name, line_height in FONTS:
        found = subprocess.run(["fc-match", "-f", "%{family}", name], stdout=subprocess.PIPE, encoding="utf-8").stdout
        if name in found.split(","):
            return name, line_height
    return None


def make(lang, out, font):
    base = os.path.join(out, "scene-" + lang)
    canvas = "color=c=0x%s:s=%dx%d:r=%d:d=%g,format=rgb24,ass=scene.ass" % (PAPER, WIDTH, HEIGHT, FPS, SECONDS)
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "scene.ass"), "w", encoding="utf-8") as f:
            f.write(subtitles(lang, *font))
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas, "-frames:v", "1", "-update", "1", base + ".png")
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas, "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                      "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                      "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", base + ".mp4")
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas, "-vf",
                      "fps=%g,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=none:"
                      "diff_mode=rectangle" % GIF_FPS, "-loop", "0", base + ".gif")
    return [base + end for end in (".png", ".gif", ".mp4")]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Draw the launch scene as a picture, a GIF and a video.")
    ap.add_argument("--lang", choices=words.LANGS, help="only this language (default: both)")
    ap.add_argument("--out", default=HERE, help="where the files go (default: docs/demo)")
    args = ap.parse_args(argv)
    if not shutil.which("ffmpeg"):
        print("I need ffmpeg to make the video, and it isn't installed.", file=sys.stderr)
        return 2
    font = find_font()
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
