"""The launch video shows what demo.py prints: all of it, in order, with keys hidden."""
import base64
import os
import re
import struct
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest import mock

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "checks"))
sys.path.insert(0, os.path.join(ROOT, "docs", "demo"))
import demo  # noqa: E402
import practice  # noqa: E402
import record  # noqa: E402
import words  # noqa: E402

EVENT = re.compile(r"Dialogue: (\d),([^,]*),([^,]*),(\w+),,0,0,0,,\{\\pos\(([\d.]+),(\d+)\)([^}]*)\}(.*)")


def colored_demo(lang):
    out = StringIO()
    with mock.patch.object(words, "COLOR", True), redirect_stdout(out):
        demo.main(["--lang", lang])
    return out.getvalue()


def events(text, look):
    """Everything drawn in one style, as (layer, start, end, x, y, tags, text)."""
    found = []
    for m in map(EVENT.fullmatch, text.splitlines()):
        if m and m.group(4) == look:
            found.append((int(m.group(1)), m.group(2), m.group(3), float(m.group(5)), int(m.group(6)),
                          m.group(7), m.group(8).replace("\\h", " ")))
    return found


def drawn_lines(text):
    """The lines as you'd read them off the picture, each piece back at its column."""
    lines = {}
    for _, _, end, x, y, tags, piece in events(text, "Text"):
        column = (x - record.LEFT) / record.COLUMN
        if "\\an8" in tags:  # placed by its middle
            column -= words.shown_width(piece) / 2
        lines[end, y] = words.pad(lines.get((end, y), ""), round(column)) + piece
    return list(lines.values())


class RecordTest(unittest.TestCase):
    def test_a_wrapped_gif_is_the_same_gif_at_the_same_size(self):
        gif = b"GIF89a" + struct.pack("<HH", 960, 540) + bytes(range(256))
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "film-en.gif")
            with open(path, "wb") as f:
                f.write(gif)
            with open(record.wrap(path), encoding="ascii") as f:
                svg = f.read()
        self.assertIn('width="960" height="540" viewBox="0 0 960 540"', svg)
        self.assertEqual(base64.b64decode(re.search(r'base64,([^"]+)"', svg).group(1)), gif)

    def test_the_readmes_show_pictures_that_are_here(self):
        for page in ("README.md", "README.ko.md"):
            with open(os.path.join(ROOT, page), encoding="utf-8") as f:
                shown = re.findall(r'(?:src|href)="(docs/[^"#]+)"', f.read())
            self.assertTrue(shown)
            for path in shown:
                self.assertTrue(os.path.isfile(os.path.join(ROOT, path)), "%s points at %s" % (page, path))

    def test_pieces_keep_their_style(self):
        self.assertEqual(record.runs("a \033[1;31mb\033[0m c"),
                         [("a ", frozenset()), ("b", frozenset({"1", "31"})), (" c", frozenset())])

    def test_time_is_written_the_way_subtitles_want(self):
        self.assertEqual((record.stamp(0), record.stamp(61.5)), ("0:00:00.00", "0:01:01.50"))

    def test_every_line_is_in_the_video_in_order(self):
        for lang in words.LANGS:
            output = colored_demo(lang)
            cut = record.scenes(output, lang)
            self.assertEqual(len(cut), 4)
            self.assertEqual("\n".join(line for scene in cut for line in scene), output.rstrip("\n"))

            text, seconds, ends = record.subtitles(output, lang, "python3 unveil/checks/demo.py")
            want = [line for line in record.plain(output).splitlines() if line.strip()]
            self.assertEqual(drawn_lines(text), ["$ python3 unveil/checks/demo.py"] + want)
            self.assertEqual(seconds, ends[-1])

    def test_table_columns_start_at_the_same_place(self):
        for name in ("OpenAI API 키", "사용자 이름이 보이는 폴더 경로"):
            pieces = record.placed("  \033[1;31m!\033[0m %s %s sk-p" % (words.pad(name, 32), words.pad("a.md:3", 28)))
            self.assertEqual([(column, text) for column, text, _ in pieces],
                             [(2, "!"), (4, name), (37, "a.md:3"), (66, "sk-p")])

    def test_every_label_has_its_box_behind_it(self):
        for lang in words.LANGS:
            text = record.subtitles(colored_demo(lang), lang, "x")[0]
            boxes = events(text, "Box")
            labels = [e for e in events(text, "Text") if "\\an8" in e[5]]
            self.assertEqual([e[6].strip() for e in labels],
                             [words.say(lang, key) for key in ("demo_before", "demo_fix", "demo_after")])
            self.assertEqual(len(boxes), len(labels))
            for box, label, tone in zip(boxes, labels, ("31", "", "32")):
                self.assertLess(box[0], label[0])  # a lower layer is drawn first
                self.assertEqual((box[1], box[2], box[4]), (label[1], label[2], label[4]))
                self.assertIn("\\c%s&\\p1" % record.color(record.BOXES[tone]), box[5])
                wide = int(box[6].split()[4])
                self.assertAlmostEqual(box[3] + wide / 2, label[3], delta=1)

    def test_everything_fits_on_the_picture(self):
        for lang in words.LANGS:
            for scene in record.scenes(colored_demo(lang), lang):
                self.assertLessEqual(record.BODY_Y + (len(scene) + 2) * record.LINE, record.HEIGHT)
                for line in scene:  # 12 pixels a column at this letter size
                    self.assertLessEqual(record.LEFT + 12 * words.shown_width(record.plain(line)), record.WIDTH)

    def test_no_key_in_the_video(self):
        for lang in words.LANGS:
            text = record.subtitles(colored_demo(lang), lang, "x")[0]
            for secret in (practice.FAKE_OPENAI, practice.FAKE_AWS):
                self.assertNotIn(secret, text)


if __name__ == "__main__":
    unittest.main()
