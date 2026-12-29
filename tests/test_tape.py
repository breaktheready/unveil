"""tape.py draws demo.tape's commands and their real output, and nothing it doesn't understand."""
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "checks"))
sys.path.insert(0, os.path.join(ROOT, "docs", "demo"))
import tape  # noqa: E402


class TapeTest(unittest.TestCase):
    def test_it_can_play_the_real_tape(self):
        with open(os.path.join(ROOT, "docs", "demo", "demo.tape"), encoding="utf-8") as f:
            steps = tape.steps(f.read())
        commands = [value for what, value in steps if what == "run"]
        for script in ("practice", "scan", "license", "publish", "card", "where", "share"):
            self.assertTrue(any(".unveil/checks/%s.py" % script in c for c in commands), script)
        self.assertIn(tape.FOLDER, commands[-1])  # it cleans up after itself
        self.assertIn(("sleep", 0.5), steps)

    def test_a_part_it_does_not_know_stops_it(self):
        with self.assertRaises(ValueError):
            tape.steps('Type "ls" Tab\n')

    def test_screen_shows_the_output_and_clear_empties_it(self):
        steps = tape.steps('Hide\nType "setup"\nEnter\nShow\nType "one"\nEnter\nSleep 1s\nType "clear" Enter\n'
                           'Type "two"\nEnter\nSleep 2s\nHide\nType "bye"\nEnter\n')
        shots = tape.screens(steps, ["", "1a\n1b\n", "", "2a\n", ""])
        shown = [lines for _, _, lines in shots]
        self.assertIn(["$ setup", "$ one", "1a", "1b", "$ "], shown)
        self.assertEqual(shown[-1], ["$ two", "2a", "$ "])
        for (_, end, _), (start, _, _) in zip(shots, shots[1:]):
            self.assertEqual(end, start)

    def test_every_line_of_the_last_screen_is_drawn(self):
        shots = [(0.0, 1.0, ["$ a", "same"]), (1.0, 2.0, ["$ b", "same"])]
        drawn = re.findall(r"Dialogue: 1,([^,]*),([^,]*),.*\}(.*)", tape.subtitles(shots))
        self.assertEqual(sorted(drawn), [("0:00:00.00", "0:00:01.00", "$\\ha"), ("0:00:00.00", "0:00:02.00", "same"),
                                         ("0:00:01.00", "0:00:02.00", "$\\hb")])


if __name__ == "__main__":
    unittest.main()
