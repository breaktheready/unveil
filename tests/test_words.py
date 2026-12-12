"""The scripts speak English and Korean. Both must say every message."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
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


if __name__ == "__main__":
    unittest.main()
