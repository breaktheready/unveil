#!/usr/bin/env python3
"""Make the launch video, GIF and pictures from what demo.py really prints.

    python3 docs/demo/record.py              # Korean and English
    python3 docs/demo/record.py --lang ko

Writes quick-<lang>.mp4, quick-<lang>.gif, quick-<lang>.svg (the same GIF inside
an SVG, the one docs/run-it-yourself.md shows), quick-<lang>-before.png and
quick-<lang>-after.png next to this file.

It runs checks/demo.py, then draws its output, every line, in order, in four
scenes. The big heading over each scene and the pace are ours; the lines below
the heading are the script's own. Mac or Linux. Needs ffmpeg (with libass) and
the font Noto Sans Mono CJK KR. This isn't part of the kit; nobody who uses
Unveil has to run it.
"""
import argparse
import base64
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "checks"))
import words  # noqa: E402

FONT = "Noto Sans Mono CJK KR"
WIDTH, HEIGHT, LEFT = 1600, 1000, 60
HEADING_Y, BODY_Y, LINE = 60, 200, 46
SIZE = 34                         # letter size of the lines below the heading
COLUMN = SIZE / 1.448 / 2         # one column in pixels: half a letter; this font's lines are 1.448 letters tall
BOX_HEIGHT = 36
STEP = 0.18                       # seconds between two lines
TYPED = 1.0                       # the command stands alone this long
HOLD = (6.0, 4.5, 6.5, 6.0)       # seconds to read each scene once it's all there

HEADINGS = {
    "en": ("Shared as it is", "Put in order", "What the world will see", "Your turn"),
    "ko": ("이대로 올린다면", "하나씩 정리하고", "공개하면 보이는 모습", "이제 내 차례"),
}

CODE = re.compile(r"\033\[([0-9;]*)m")
BACK, TEXT, DIM, RED, GREEN = "1E1E2E", "CDD6F4", "8F95B0", "F38BA8", "A6E3A1"
# Labels in a filled box. White letters, so they'd still read if the box failed to draw.
BOXES = {"31": "C03A5B", "32": "2F8F4E", "": "5B6078"}


def plain(text):
    return CODE.sub("", text)


def runs(line):
    """A line of terminal output as (text, set of style codes) pieces."""
    pieces, on, at = [], frozenset(), 0
    for m in CODE.finditer(line):
        if m.start() > at:
            pieces.append((line[at:m.start()], on))
        on = frozenset(c for c in m.group(1).split(";") if c not in ("", "0"))
        at = m.end()
    if at < len(line):
        pieces.append((line[at:], on))
    return pieces


def scenes(output, lang):
    """The output cut into before, fix, after and "now yours". No line is dropped."""
    lines = output.rstrip("\n").split("\n")
    bare = [plain(line) for line in lines]
    starts = [0]
    for key in ("demo_fix", "demo_after"):
        label = " %s  " % words.say(lang, key)  # two spaces: in Korean one label begins with the other
        starts.append(next(i for i, line in enumerate(bare) if line.startswith(label)))
    starts.append(bare.index(words.say(lang, "demo_yours")))
    return [lines[a:b] for a, b in zip(starts, starts[1:] + [len(lines)])]


def color(rgb):
    """RRGGBB the way subtitle files write it: blue first."""
    return "&H00%s%s%s" % (rgb[4:6], rgb[2:4], rgb[0:2])


def stamp(seconds):
    n = int(round(seconds * 100))
    return "%d:%02d:%02d.%02d" % (n // 360000, n // 6000 % 60, n // 100 % 60, n % 100)


def placed(line):
    """A line of output as (column, text, style codes) pieces, each to be drawn at its own column.

    The font draws Korean letters a little narrower than two columns, so whatever
    follows them would slide left. Starting afresh after every gap of two or more
    spaces keeps tables straight.
    """
    pieces, column = [], 0
    for text, on in runs(line):
        boxed = "7" in on  # a label keeps the spaces at its sides
        for part in [text] if boxed else re.split(r"(?<=  )(?=[^ ])", text):
            bare = part if boxed else part.strip(" ")
            if bare:
                pieces.append((column + part.index(bare), bare, on))
            column += words.shown_width(part)
    return pieces


def escaped(text):
    """Text the way subtitle files want it. Hard spaces keep the columns."""
    return text.replace("{", "\\{").replace("}", "\\}").replace(" ", "\\h")


def subtitles(output, lang, command):
    """The whole video as an ASS subtitle file. Returns (file text, seconds, end of each scene)."""
    style = "Style: %s,%s,%d,%s,%s,%s,%s,%d,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1"
    white, back = color("FFFFFF"), color(BACK)
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % WIDTH, "PlayResY: %d" % HEIGHT,
            "WrapStyle: 2", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding",
            style % ("Text", FONT, SIZE, color(TEXT), white, back, back, 0),
            style % ("Box", FONT, SIZE, white, white, back, back, 0),
            style % ("Heading", FONT, 80, white, white, back, back, -1)]
    head += ["", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]

    events, ends, now = [], [], 0.0

    def show(start, end, look, x, y, tags, text):
        layer = 0 if look == "Box" else 1  # boxes go behind the letters
        events.append("Dialogue: %d,%s,%s,%s,,0,0,0,,{\\pos(%.1f,%d)%s}%s"
                      % (layer, stamp(start), stamp(end), look, x, y, tags, text))

    def show_line(start, end, y, line):
        for column, text, on in placed(line):
            x = LEFT + column * COLUMN
            if "7" in on:
                # Drawn as a shape: a subtitle style with a filled background didn't show up in the video.
                wide = words.shown_width(text) * COLUMN
                box = BOXES["31" if "31" in on else "32" if "32" in on else ""]
                show(start, end, "Box", x, y, "\\c%s&\\p1" % color(box),
                     "m 0 0 l %d 0 %d %d 0 %d" % (round(wide), round(wide), BOX_HEIGHT, BOX_HEIGHT))
                # The label sits in the middle of its box.
                show(start, end, "Text", x + wide / 2, y, "\\an8\\c%s&\\b1" % white, escaped(text))
                continue
            tone = RED if "31" in on else GREEN if "32" in on else DIM if "2" in on else TEXT
            show(start, end, "Text", x, y, "\\c%s&\\b%d\\u%d" % (color(tone), "1" in on, "4" in on), escaped(text))

    for n, lines in enumerate(scenes(output, lang)):
        waits = [i * STEP for i in range(len(lines))]
        if n == 0:
            lines = ["$ " + command, ""] + lines
            waits = [0, 0] + [TYPED + w for w in waits]
        end = now + waits[-1] + HOLD[n]
        show(now, end, "Heading", LEFT, HEADING_Y, "", escaped(HEADINGS[lang][n]))
        for i, line in enumerate(lines):
            show_line(now + waits[i], end, BODY_Y + i * LINE, line)
        ends.append(end)
        now = end
    return "\n".join(head + events) + "\n", now, ends


def capture(lang):
    """Run the demo the way someone who just cloned Unveil would. Returns (command, its output)."""
    args = ["unveil/checks/demo.py"] + (["--lang", lang] if lang != "en" else [])
    with tempfile.TemporaryDirectory() as folder:
        os.symlink(ROOT, os.path.join(folder, "unveil"))
        env = dict(os.environ, UNVEIL_COLOR="always", UNVEIL_LANG=lang, PYTHONDONTWRITEBYTECODE="1")
        out = subprocess.run([sys.executable] + args, cwd=folder, env=env, check=True,
                             stdout=subprocess.PIPE, encoding="utf-8").stdout
    return " ".join(["python3"] + args), out


def missing():
    """What this computer still needs, in plain words, or None."""
    if not shutil.which("ffmpeg"):
        return "I need ffmpeg to make the video, and it isn't installed."
    found = ""
    if shutil.which("fc-match"):
        found = subprocess.run(["fc-match", "-f", "%{family}", FONT], stdout=subprocess.PIPE, encoding="utf-8").stdout
    if FONT not in found:
        return "I need the font %s, or the columns won't line up. On Ubuntu: sudo apt install fonts-noto-cjk" % FONT
    return None


def ffmpeg(cwd, *args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + list(args), cwd=cwd, check=True)


def wrap(gif):
    """Put a GIF inside an SVG of the same size, so it can be pushed as text. Returns the SVG's path."""
    with open(gif, "rb") as f:
        data = f.read()
    size = 'width="%d" height="%d"' % struct.unpack("<HH", data[6:10])
    path = os.path.splitext(gif)[0] + ".svg"
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" %s viewBox="0 0 %d %d"><image %s '
                'href="data:image/gif;base64,%s"/></svg>\n'
                % ((size,) + struct.unpack("<HH", data[6:10]) + (size, base64.b64encode(data).decode("ascii"))))
    return path


def record(lang, out):
    command, output = capture(lang)
    text, seconds, ends = subtitles(output, lang, command)
    base = os.path.join(out, "quick-" + lang)
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "demo.ass"), "w", encoding="utf-8") as f:
            f.write(text)
        ffmpeg(folder, "-f", "lavfi", "-i", "color=c=0x%s:s=%dx%d:r=30:d=%.2f" % (BACK, WIDTH, HEIGHT, seconds),
               "-vf", "ass=demo.ass", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", base + ".mp4")
        ffmpeg(folder, "-i", base + ".mp4", "-vf",
               "fps=10,scale=1200:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];"
               "[b][p]paletteuse=dither=none", base + ".gif")
        for name, end in (("before", ends[0]), ("after", ends[2])):
            ffmpeg(folder, "-ss", "%.2f" % (end - 0.5), "-i", base + ".mp4", "-frames:v", "1", "-update", "1",
                   "%s-%s.png" % (base, name))
    wrap(base + ".gif")
    return [base + end for end in (".mp4", ".gif", ".svg", "-before.png", "-after.png")]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make the launch video, GIF and pictures from the real demo output.")
    ap.add_argument("--lang", choices=words.LANGS, help="only this language (default: both)")
    ap.add_argument("--out", default=HERE, help="where the files go (default: docs/demo)")
    args = ap.parse_args(argv)
    problem = missing()
    if problem:
        print(problem, file=sys.stderr)
        return 2
    for lang in [args.lang] if args.lang else words.LANGS:
        for path in record(lang, os.path.abspath(args.out)):
            print("%s  %d KB" % (os.path.relpath(path), os.path.getsize(path) // 1024))
    print("Watch each one once, start to finish, before you post it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
