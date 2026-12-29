"""The launch film shows the demo's real findings, and a short form of the start sentence."""
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "checks"))
sys.path.insert(0, os.path.join(ROOT, "docs", "demo"))
import film  # noqa: E402
import practice  # noqa: E402
import words  # noqa: E402

LINE = 1.448
READMES = {"en": "README.md", "ko": "README.ko.md"}


def letters(items):
    """What you can read in one frame."""
    return [item.split("}", 1)[1].replace("\\h", " ") for item in items if "\\p4" not in item]


class FilmTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seen = {lang: film.look(lang) for lang in words.LANGS}

    def frame(self, t, lang):
        return letters(film.draw(t, lang, LINE, *self.seen[lang]))

    def test_it_is_between_24_and_27_seconds(self):
        self.assertTrue(24 <= film.SECONDS <= 27)

    def test_six_real_findings_then_zero(self):
        for lang in words.LANGS:
            rows, left = self.seen[lang]
            self.assertEqual((len(rows), left), (6, 0))
            check = self.frame(film.TIDY - 0.5, lang)
            self.assertIn("6", check)
            for what, place, match, _ in rows:
                for piece in (what, place, match):
                    self.assertIn(piece, check)
            self.assertIn("0", self.frame(film.GO - 0.5, lang))

    def test_the_last_frame_is_the_short_start_sentence(self):
        # The film says it short, with no colon; the README and the demo say
        # the same thing in full. Both point at the same address.
        short = {"en": "Check before I publish github.com/breaktheready/unveil",
                 "ko": "공개 전에 살펴봐 줘 github.com/breaktheready/unveil"}
        for lang in words.LANGS:
            with open(os.path.join(ROOT, READMES[lang]), encoding="utf-8") as f:
                readme = f.read()
            self.assertIn("```text\n%s\n```" % words.say(lang, "demo_prompt"), readme)
            self.assertEqual(" ".join(film.TEXT[lang]["prompt"]), short[lang])
            self.assertIn("github.com/breaktheready/unveil", words.say(lang, "demo_prompt"))
            last = self.frame(film.SECONDS - 1 / film.FPS, lang)
            for part in film.TEXT[lang]["prompt"]:
                self.assertIn(part, last)

    def test_the_first_frame_is_not_empty(self):
        for lang in words.LANGS:
            self.assertEqual(self.frame(0, lang), [film.TEXT[lang]["made"][0]])

    def test_the_button_keeps_its_label_and_gets_the_stamp(self):
        for lang in words.LANGS:
            button = film.TEXT[lang]["button"]
            self.assertEqual(button, {"en": "Publish", "ko": "공개하기"}[lang])
            before, after = self.frame(film.PRESS, lang), self.frame(film.START - 0.5, lang)
            self.assertIn(button, before)
            self.assertNotIn(film.scene.SIGNATURE, before)
            self.assertIn(button, after)
            self.assertIn(film.scene.SIGNATURE, after)

    def test_one_vivid_color_at_a_time(self):
        vivid = {film.record.color(tone) for tone in (film.CORAL, film.GREEN)}
        for n in range(round(film.SECONDS * film.FPS)):
            text = "".join(film.draw(n / film.FPS, "ko", LINE, *self.seen["ko"]))
            self.assertLessEqual(sum(tone in text for tone in vivid), 1, n / film.FPS)

    def test_no_key_in_the_film(self):
        for lang in words.LANGS:
            text = film.subtitles(lang, "x", LINE, *self.seen[lang])
            for secret in (practice.FAKE_OPENAI, practice.FAKE_AWS):
                self.assertNotIn(secret[:8], text)


if __name__ == "__main__":
    unittest.main()
