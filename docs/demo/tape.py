#!/usr/bin/env python3
"""Play demo.tape and draw what the terminal really shows, without VHS.

    python3 docs/demo/tape.py

Runs every command in demo.tape for real, on the practice project in
/tmp/unveil-demo (removed at the end), and draws the screen line by line. Writes demo.mp4, demo.gif and demo.svg (the same GIF inside an SVG,
the one docs/run-it-yourself.md shows) next to this file.

The commands, their output and the pauses come from the tape. The typing pace
and the letters are ours. It knows only what demo.tape uses: Type, Enter, Sleep,
Hide and Show. Mac or Linux, with the same needs as record.py. This isn't part
of the kit; nobody who uses Unveil has to run it.
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "checks"))
sys.path.insert(0, HERE)
import record  # noqa: E402
import words  # noqa: E402

WIDTH, HEIGHT, EDGE = 1600, 1080, 32
SIZE, LINE = 28, 25
COLUMN = SIZE / 1.448 / 2  # see record.py
ROWS = (HEIGHT - 2 * EDGE) // LINE
COLUMNS = int((WIDTH - 2 * EDGE) / COLUMN)
KEY, CHUNK = 0.022, 3      # seconds a letter takes, and how many appear at once
FOLDER = "/tmp/unveil-demo"  # the one demo.tape works in
MARK = "\x1e"              # between two commands' output
TONES = {"31": record.RED, "32": record.GREEN, "33": "F9E2AF", "2": record.DIM}
TOKEN = re.compile(r'Type\s+(?:"([^"]*)"|`([^`]*)`)|(Enter|Hide|Show)\b|Sleep\s+([\d.]+)(ms|s)')


def steps(tape):
    """The tape as (what, value) pairs: ("run", command), ("sleep", seconds), ("hide"/"show", None)."""
    out, typed = [], ""
    for line in tape.splitlines():
        if not re.match(r"(Type|Enter|Hide|Show|Sleep)\b", line):
            continue
        rest = TOKEN.sub("", line).strip()
        if rest:
            raise ValueError("I don't know how to play this part of the tape: %s" % rest)
        for m in TOKEN.finditer(line):
            if m.group(3) == "Enter":
                out.append(("run", typed))
                typed = ""
            elif m.group(3):
                out.append((m.group(3).lower(), None))
            elif m.group(4):
                out.append(("sleep", float(m.group(4)) / (1000 if m.group(5) == "ms" else 1)))
            else:
                typed += m.group(1) if m.group(1) is not None else m.group(2)
    return out


def is_clear(command):
    return re.search(r"(^|&& )clear$", command) is not None


def outputs(commands):
    """Run the commands in one shell, in order. Returns what each one printed."""
    # "clear" would only print codes for a real window; the drawing does that part.
    script = "".join("%s\nprintf '%s'\n" % (re.sub(r"(^|&& )clear$", r"\1true", c), MARK) for c in commands)
    env = dict(os.environ, UNVEIL_LANG="en", PYTHONDONTWRITEBYTECODE="1", GIT_AUTHOR_NAME="Mina",
               GIT_AUTHOR_EMAIL="mina@example.com", GIT_COMMITTER_NAME="Mina", GIT_COMMITTER_EMAIL="mina@example.com")
    done = subprocess.run(["bash", "--norc", "--noprofile"], input=script, cwd=ROOT, env=env, encoding="utf-8",
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    parts = done.stdout.split(MARK)
    if len(parts) != len(commands) + 1:
        raise RuntimeError("the shell stopped partway:\n" + record.plain(done.stdout))
    return parts[:-1]


def wrapped(line):
    """A line cut where the window ends, like a terminal does."""
    if words.shown_width(record.plain(line)) <= COLUMNS:
        return [line]
    text = record.plain(line)  # only typed commands get this long, and those have no colors
    return [text[i:i + COLUMNS] for i in range(0, len(text), COLUMNS)]


def screens(tape, printed):
    """What the window shows over time, as (start, end, lines)."""
    shots, screen, now, hidden, results = [], [], 0.0, False, iter(printed)

    def hold(seconds, extra=()):
        nonlocal now
        if seconds and not hidden:
            shots.append((now, now + seconds, (screen + list(extra))[-ROWS:]))
            now += seconds

    for what, value in tape:
        if what in ("hide", "show"):
            hidden = what == "hide"
        elif what == "sleep":
            hold(value, ["$ "])
        else:
            for n in range(0, len(value), CHUNK):
                hold(KEY * CHUNK, wrapped("$ " + value[:n + CHUNK]))
            out = next(results)
            if is_clear(value):
                screen = []
                continue
            screen += wrapped("$ " + value)
            for line in out.splitlines():
                screen += wrapped(line)
            hold(0.2, ["$ "])
    return shots


def subtitles(shots):
    """The screens as an ASS subtitle file. A line that stays put is drawn once."""
    white, back = record.color("FFFFFF"), record.color(record.BACK)
    events, open_ = [], {}

    def close(row, end):
        start, line = open_.pop(row)
        y = EDGE + row * LINE
        for column, text, on in record.placed(line):
            x = EDGE + column * COLUMN
            tone = next((TONES[c] for c in ("31", "32", "33", "2") if c in on), record.TEXT)
            if "7" in on:
                box = record.BOXES["31" if "31" in on else "32" if "32" in on else ""]
                wide = round(words.shown_width(text) * COLUMN)
                draw(0, start, end, x, y, "\\c%s&\\p1" % record.color(box),
                     "m 0 0 l %d 0 %d %d 0 %d" % (wide, wide, LINE, LINE))
                x, tone = x + wide / 2, "FFFFFF"
                draw(1, start, end, x, y, "\\an8\\c%s&\\b1" % white, record.escaped(text))
                continue
            draw(1, start, end, x, y, "\\c%s&\\b%d\\u%d" % (record.color(tone), "1" in on, "4" in on),
                 record.escaped(text))

    def draw(layer, start, end, x, y, tags, text):
        events.append("Dialogue: %d,%s,%s,Text,,0,0,0,,{\\pos(%.1f,%d)%s}%s"
                      % (layer, record.stamp(start), record.stamp(end), x, y, tags, text))

    for start, _, lines in shots:
        for row in list(open_):
            if row >= len(lines) or open_[row][1] != lines[row]:
                close(row, start)
        for row, line in enumerate(lines):
            open_.setdefault(row, (start, line))
    for row in list(open_):
        close(row, shots[-1][1])

    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % WIDTH, "PlayResY: %d" % HEIGHT,
            "WrapStyle: 2", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: Text,%s,%d,%s,%s,%s,%s,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1"
            % (record.FONT, SIZE, white, white, back, back),
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    return "\n".join(head + events) + "\n"


def main():
    problem = record.missing()
    if not problem and os.path.exists(FOLDER):
        problem = "%s is already there, and the tape would delete it. Move it away first." % FOLDER
    if problem:
        print(problem, file=sys.stderr)
        return 2
    with open(os.path.join(HERE, "demo.tape"), encoding="utf-8") as f:
        tape = steps(f.read())
    shots = screens(tape, outputs([value for what, value in tape if what == "run"]))
    base = os.path.join(HERE, "demo")
    with tempfile.TemporaryDirectory() as folder:
        with open(os.path.join(folder, "demo.ass"), "w", encoding="utf-8") as f:
            f.write(subtitles(shots))
        record.ffmpeg(folder, "-f", "lavfi", "-i",
                      "color=c=0x%s:s=%dx%d:r=25:d=%.2f" % (record.BACK, WIDTH, HEIGHT, shots[-1][1]),
                      "-vf", "ass=demo.ass", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                      "-movflags", "+faststart", base + ".mp4")
        record.ffmpeg(folder, "-i", base + ".mp4", "-vf",
                      "fps=8,scale=1200:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=48[p];"
                      "[b][p]paletteuse=dither=none", base + ".gif")
    record.wrap(base + ".gif")
    for end in (".mp4", ".gif", ".svg"):
        print("%s  %d KB" % (os.path.relpath(base + end), os.path.getsize(base + end) // 1024))
    print("Watch it once, start to finish, before you post it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
