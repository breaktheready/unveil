"""The scripts speak English and Korean. Both must say every message."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import card  # noqa: E402
import publish  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402


def blanks(text):
    return re.findall(r"%[sd]", text)


class WordsTest(unittest.TestCase):
    def test_every_message_is_in_both_languages(self):
        en, ko = words.WORDS["en"], words.WORDS["ko"]
        self.assertEqual(sorted(set(en) - set(ko)), [], "missing in Korean")
        self.assertEqual(sorted(set(ko) - set(en)), [], "missing in English")

    def test_both_languages_fill_in_the_same_blanks(self):
        en, ko = words.WORDS["en"], words.WORDS["ko"]
        for key in en:
            self.assertEqual(blanks(en[key]), blanks(ko[key]), key)

    def test_every_finding_has_a_korean_name(self):
        names = {d for _, d, _ in scan.CONTENT_RULES}
        names |= {d for _, d in scan.RISKY_FILENAMES}
        names |= {d for _, d in publish.DEFAULT_DENY}
        self.assertEqual(sorted(names - set(words.KO_WHAT)), [])



ESC = re.compile(r"\033\[[0-9;]*m")


class ColorTest(unittest.TestCase):
    """Color is for a person at a terminal. An AI tool reading a pipe gets plain text."""

    def setUp(self):
        self.env = dict(os.environ)
        for k in ("UNVEIL_COLOR", "NO_COLOR", "TERM"):
            os.environ.pop(k, None)

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.env)
        words.COLOR = False

    class Tty:
        def __init__(self, tty):
            self.tty = tty

        def isatty(self):
            return self.tty

    def test_a_pipe_gets_no_color(self):
        self.assertFalse(words.wants_color(self.Tty(False)))

    def test_ai_tools_that_set_force_color_still_get_plain_text(self):
        os.environ["FORCE_COLOR"] = "1"
        self.assertFalse(words.wants_color(self.Tty(False)))

    def test_no_color_and_dumb_terminals_win(self):
        if sys.platform != "win32":
            self.assertTrue(words.wants_color(self.Tty(True)))
        os.environ["NO_COLOR"] = "1"
        self.assertFalse(words.wants_color(self.Tty(True)))
        os.environ.pop("NO_COLOR")
        os.environ["TERM"] = "dumb"
        self.assertFalse(words.wants_color(self.Tty(True)))

    def test_unveil_color_decides_outright(self):
        os.environ["UNVEIL_COLOR"] = "always"
        self.assertTrue(words.wants_color(self.Tty(False)))
        os.environ["UNVEIL_COLOR"] = "never"
        self.assertFalse(words.wants_color(self.Tty(True)))

    def test_paint_is_a_no_op_when_off(self):
        words.COLOR = False
        self.assertEqual(words.paint("hello", "bold", "green"), "hello")

    def test_colored_card_says_exactly_what_the_plain_one_says(self):
        c = {"title": "Receipt Buddy", "has_title": True, "line": "Turns receipts into a summary.",
             "files": 4, "license": None, "left_behind": [".env"], "versions": 1}
        plain = card.render(c)
        words.COLOR = True
        colored = card.render(c)
        self.assertNotEqual(plain, colored)
        self.assertEqual(ESC.sub("", colored), plain)

    def test_colored_scan_report_lines_up_like_the_plain_one(self):
        findings = [{"rule": "openai-key", "what": "OpenAI API key", "path": "src/config.py", "line": 2,
                     "where": "files", "match": "sk-p…(44 chars)", "stays_behind": False},
                    {"rule": "risky-file", "what": "environment file", "path": ".env", "line": None,
                     "where": "files", "match": ".env", "stays_behind": True}]
        plain = scan.report(findings)
        words.COLOR = True
        self.assertEqual(ESC.sub("", scan.report(findings)), plain)

    def test_words_that_matter_are_never_in_yellow_or_cyan(self):
        # Yellow and cyan fade to about 3:1 on white terminals (macOS Terminal's default).
        # Anything a person has to read stays in their own text color: bold or underline instead.
        findings = [{"rule": "openai-key", "what": "OpenAI API key", "path": "src/config.py", "line": 2,
                     "where": "files", "match": "sk-p…(44 chars)", "stays_behind": False}]
        words.COLOR = True
        out = scan.report(findings) + card.render(
            {"title": "", "has_title": False, "line": "", "files": 1, "license": None,
             "left_behind": [], "versions": 1})
        self.assertNotIn("\033[33m", out)
        self.assertNotIn("\033[36m", out)
        self.assertNotIn(";33m", out)
        self.assertNotIn(";36m", out)


class NeedGitTest(unittest.TestCase):
    def test_missing_git_gets_plain_words_not_a_traceback(self):
        from unittest import mock
        from io import StringIO
        err = StringIO()
        with mock.patch.object(words.shutil, "which", return_value=None), \
                mock.patch.object(words.sys, "stderr", err):
            with self.assertRaises(SystemExit) as stop:
                words.need_git(["unveil-practice", "--lang", "ko"])
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("git을 찾지 못했어요", err.getvalue())

    def test_git_there_means_nothing_happens(self):
        from unittest import mock
        with mock.patch.object(words.shutil, "which", return_value="/usr/bin/git"):
            self.assertIsNone(words.need_git(["x"]))


class CalmStopTest(unittest.TestCase):
    def test_ctrl_c_ends_with_one_calm_line(self):
        import subprocess
        code = ("import sys, words; sys.argv = ['x', '--lang', 'en']; "
                "words.setup_output(); raise KeyboardInterrupt")
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           cwd=os.path.join(os.path.dirname(__file__), "..", "checks"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Stopped. Nothing has left your computer.", r.stderr)
        self.assertNotIn("Traceback", r.stderr)


class CardShapeTest(unittest.TestCase):
    def test_lines_frame_what_goes_out_and_never_get_too_wide(self):
        long = "A" * 200
        out = card.render({"title": long, "has_title": True, "line": long, "files": 1,
                           "license": "MIT license", "left_behind": [".env"], "versions": 1})
        rules = [l for l in out.splitlines() if l.strip().startswith("─")]
        self.assertEqual(len(rules), 2)
        # Korean consoles draw this line twice as wide; 38 x 2 still fits 80 columns.
        self.assertTrue(all(len(l.strip()) <= 38 for l in rules))
        lines = out.splitlines()
        self.assertLess(lines.index(rules[1]), [i for i, l in enumerate(lines) if ".env" in l][0])


if __name__ == "__main__":
    unittest.main()
