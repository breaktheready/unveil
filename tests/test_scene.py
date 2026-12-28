"""The launch scene tells the demo's story: the same six findings, then none, and no key in sight."""
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "checks"))
sys.path.insert(0, os.path.join(ROOT, "docs", "demo"))
import demo  # noqa: E402
import practice  # noqa: E402
import scan  # noqa: E402
import scene  # noqa: E402
import words  # noqa: E402

LINE = 1.448
POSITION = re.compile(r"\\pos\((-?[\d.]+),(-?[\d.]+)\)")


def letters(items):
    """What you can read in one frame."""
    return [item.split("}", 1)[1].replace("\\h", " ") for item in items if "\\p4" not in item]


class SceneTest(unittest.TestCase):
    def test_the_numbers_are_the_ones_the_demo_finds(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(scan.remove_tree, tmp)
        before, after, _ = demo.walk(tmp, "en")
        self.assertEqual(scene.counts(0), (len(before), len(after)))
        for lang in words.LANGS:
            self.assertEqual(len(scene.TEXT[lang]["chips"]), len(before))

    def test_the_first_picture_tells_it_all_and_the_loop_has_no_jump(self):
        for lang in words.LANGS:
            first = scene.draw(0, lang, LINE)
            self.assertEqual(first, scene.draw(scene.SECONDS - 1 / scene.FPS, lang, LINE))
            say = scene.TEXT[lang]
            self.assertEqual(sorted(letters(first)),
                             sorted([say["title"], say["before"], say["after"], "6", "0", scene.SIGNATURE]
                                    + [say["found"], say["button"]] * 2 + list(say["chips"])))

    def test_left_counts_up_then_right_counts_down(self):
        frames = [n / scene.FPS for n in range(round(scene.SECONDS * scene.FPS))]
        moments = [scene.counts(t) for t in frames if t >= scene.POP]
        left = [a for a, _ in moments if a is not None]
        right = [b for _, b in moments if b is not None]
        self.assertEqual(sorted(set(left)), [1, 2, 3, 4, 5, 6])
        self.assertEqual(left, sorted(left))
        self.assertEqual((right[0], right[-1]), (6, 0))
        self.assertEqual(right, sorted(right, reverse=True))

    def test_the_stamp_comes_only_after_zero(self):
        for lang in words.LANGS:
            for n in range(round(scene.POP * scene.FPS), round(scene.SECONDS * scene.FPS)):
                t = n / scene.FPS
                if scene.SIGNATURE in letters(scene.draw(t, lang, LINE)):
                    self.assertEqual(scene.counts(t)[1], 0)

    def test_everything_stays_on_the_picture(self):
        for lang in words.LANGS:
            for n in range(0, round(scene.SECONDS * scene.FPS), 5):
                for item in scene.draw(n / scene.FPS, lang, LINE):
                    x, y = map(float, POSITION.search(item).groups())
                    self.assertTrue(0 <= x <= scene.WIDTH and 0 <= y <= scene.HEIGHT, item[:60])

    def test_no_key_in_the_scene(self):
        for lang in words.LANGS:
            text = scene.subtitles(lang, "x", LINE)
            for secret in (practice.FAKE_OPENAI, practice.FAKE_AWS):
                self.assertNotIn(secret[:8], text)


if __name__ == "__main__":
    unittest.main()
