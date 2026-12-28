#!/usr/bin/env python3
"""Draw the launch film: the worry, the pause before Publish, six findings, zero, then how to start.

    python3 docs/demo/film.py              # Korean and English
    python3 docs/demo/film.py --lang ko

Writes film-<lang>.mp4 (1920x1080, no sound) and film-<lang>.gif (960x540) next to this file.

The six findings aren't typed in: checks/demo.py runs on its made-up app and
the film draws what it found, keys masked. The rest is a drawing. Mac or Linux.
Needs what scene.py needs. This isn't part of the kit; nobody who uses Unveil
has to run it.
"""
import argparse
import math
import os
import re
import shutil
import sys
import tempfile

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

# When each scene starts, in seconds. The last one stays until the end.
MADE, DOUBT, NAME, CHECK, TIDY, ZERO, GO, START, SECONDS = 0, 3.6, 8.0, 10.2, 15.4, 19.2, 21.8, 24.6, 30.0
FOUND, FOUND_GAP = CHECK + 0.7, 0.36
TICK, TICK_GAP = TIDY + 0.8, 0.55
COUNT, COUNTED = ZERO + 0.4, ZERO + 1.3
PRESS = GO + 0.85
STAMP = PRESS + 0.35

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


def said(f, t, start, end, x, y, em, tone, text, side=5, weight=700):
    """Words that rise in and fade out."""
    p, gone = ease(ramp(t, start, start + 0.6)), ramp(t, end - 0.35, end)
    f.at(solid=p * (1 - gone))
    f.write(x, y + 26 * (1 - p) - 10 * gone, em, tone, text, side, weight)
    f.at()


def shown(t, start, end):
    """How visible a scene's shapes are."""
    return ease(ramp(t, start, start + 0.6)) * (1 - ramp(t, end - 0.35, end))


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
    return sum(t >= FOUND + FOUND_GAP * n for n in range(len(rows)))


def left_at(t, rows, left):
    """The big number in the zero scene."""
    return round(len(rows) + (left - len(rows)) * smooth(ramp(t, COUNT, COUNTED)))


def draw(t, lang, line_height, rows, left):
    say, f, mid = TEXT[lang], scene.Frame(line_height), WIDTH / 2

    if t < DOUBT:
        # Already there on the first frame: a player that isn't playing shows that one.
        said(f, t, MADE - 1, MADE + 1.8, mid, 440, 120, INK, say["made"][0])
        said(f, t, MADE + 1.7, DOUBT, mid, 440, 120, INK, say["made"][1])

    elif t < NAME:
        said(f, t, DOUBT, NAME, mid, 230, 104, INK, say["doubt"])
        solid = shown(t, DOUBT + 0.2, NAME)
        button(f, 500, say["button"], 0, 1, solid)
        for n, worry in enumerate(say["worries"]):
            start = DOUBT + 1.1 + 1.6 * n
            said(f, t, start, min(start + 1.6, NAME), mid, 720, 56, GREY, worry, weight=500)
        # The pointer comes close, waits, and backs away without pressing.
        near = smooth(ramp(t, DOUBT + 0.4, DOUBT + 1.3)) - 0.45 * smooth(ramp(t, DOUBT + 2.8, DOUBT + 3.8))
        if solid > 0.5:
            scene.pointer(f, 1240 - 330 * near, 760 - 230 * near + 3 * math.sin(5 * t), 1.25)

    elif t < CHECK:
        said(f, t, NAME, CHECK, mid, 390, 220, INK, "Unveil", weight=800)
        said(f, t, NAME + 0.35, CHECK, mid, 570, 60, GREY, say["name"], weight=500)

    elif t < TIDY:
        solid, count = shown(t, CHECK, TIDY), found_by(t, rows)
        said(f, t, CHECK, TIDY, mid, 82, 60, INK, say["check"])
        latest = FOUND + FOUND_GAP * (count - 1)
        f.at(300, 420, 1 + 0.10 * (1 - ramp(t, latest, latest + 0.25)) * bool(count), 0, solid)
        f.write(0, 0, 340, CORAL if count else LINE, str(count), weight=800)
        f.at(solid=solid)
        f.write(300, 640, 46, GREY, say["found"], weight=500)
        card(f, 560, 160, 960, 620, solid)
        for n, (what, place, match, tone) in enumerate(rows):
            start, y = FOUND + FOUND_GAP * n, 224 + 98 * n
            f.at(solid=solid * ramp(t, start, start + 0.15))
            f.fill(tone, box(584, y - 44, 912, 88, 20))
            f.at()
            said(f, t, start, TIDY, 616, y - 19, 36, INK, what, side=4)
            said(f, t, start, TIDY, 616, y + 23, 28, DARK_GREY, place, side=4, weight=500)
            said(f, t, start, TIDY, 1464, y, 32, INK, match, side=6)
        said(f, t, CHECK + 0.3, TIDY, mid, 846, 30, GREY, say["real"], weight=500)

    elif t < ZERO:
        said(f, t, TIDY, ZERO, mid, 150, 88, INK, say["tidy"])
        for n, step in enumerate(say["steps"]):
            y, done = 318 + 104 * n, TICK + TICK_GAP * n
            f.at(solid=shown(t, TIDY + 0.15, ZERO))
            f.fill(LINE, oval(416, y, 28))
            f.fill(PAPER, oval(416, y, 24.5))
            tick(f, 416, y, spring(ramp(t, done, done + 0.3)), shown(t, TIDY + 0.15, ZERO))
            f.at(solid=shown(t, TIDY + 0.15, ZERO))
            f.write(476, y - 2, 56, mix(GREY, INK, ramp(t, done, done + 0.3)), step, 4, 700)
            f.at()
        said(f, t, TICK + 0.6, ZERO, mid, 780, 46, GREY, say["decide"], weight=500)

    elif t < GO:
        now = left_at(t, rows, left)
        f.at(mid, 380, 1, 0, shown(t, ZERO, GO))
        f.write(0, 0, 480, CORAL if now else GREEN, str(now), weight=800)
        f.at()
        if not left:
            tick(f, mid + 190, 560, 1.7 * spring(ramp(t, COUNTED, COUNTED + 0.35)), shown(t, COUNTED, GO))
        said(f, t, ZERO + 0.2, GO, mid, 740, 64, INK, say["zero"])

    elif t < START:
        said(f, t, GO, START, mid, 270, 96, INK, say["go"])
        solid = shown(t, GO + 0.1, START)
        size = 1 - 0.07 * math.sin(math.pi * ramp(t, PRESS - 0.05, PRESS + 0.2))
        button(f, 510, say["button"], ramp(t, PRESS + 0.05, PRESS + 0.2), size, solid)
        scene.stamp(f, mid, 710, ramp(t, STAMP, STAMP + 0.2), 1.35, -5, solid)
        if solid > 0.5:
            near = smooth(ramp(t, GO + 0.3, PRESS - 0.1))
            scene.pointer(f, 1240 - 330 * near, 760 - 235 * near, 1.25 * size)

    else:
        said(f, t, START, SECONDS + 1, mid, 150, 88, INK, say["start"])
        said(f, t, START + 0.2, SECONDS + 1, mid, 256, 44, GREY, say["paste"], weight=500)
        card(f, 130, 340, 1340, 300, shown(t, START + 0.3, SECONDS + 1))
        for n, (part, em) in enumerate(zip(say["prompt"], (46, 35, 46))):
            said(f, t, START + 0.6 + 0.3 * n, SECONDS + 1, 184, 410 + 80 * n, em, INK, part, side=4)
        said(f, t, START + 1.4, SECONDS + 1, mid, 738, 64, INK, "Unveil", weight=800)
        said(f, t, START + 1.4, SECONDS + 1, mid, 806, 36, GREY, "github.com/breaktheready/unveil", weight=500)
    return f.items


def subtitles(lang, font, line_height, rows, left):
    return scene.as_file(lambda t: draw(t, lang, line_height, rows, left), SECONDS, WIDTH, HEIGHT, font)


def make(lang, out, font):
    base = os.path.join(out, "film-" + lang)
    canvas = "color=c=0x%s:s=%%s:r=%d:d=%g,format=rgb24,ass=film.ass" % (PAPER, FPS, SECONDS)
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "film.ass"), "w", encoding="utf-8") as f:
            f.write(subtitles(lang, *font, *look(lang)))
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas % "1920x1080", "-vf",
                      "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                      "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                      "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", base + ".mp4")
        record.ffmpeg(folder, "-f", "lavfi", "-i", canvas % "960x540", "-vf",
                      "fps=%g,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none:"
                      "diff_mode=rectangle" % GIF_FPS, "-loop", "0", base + ".gif")
    return [base + end for end in (".mp4", ".gif")]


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
