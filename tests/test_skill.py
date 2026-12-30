"""The skill file is only a door to the guides. Make sure the door opens."""
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class SkillTest(unittest.TestCase):
    def test_header_is_what_ai_tools_expect(self):
        text = read("skills", "unveil", "SKILL.md")
        head = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
        fields = dict(line.split(": ", 1) for line in head.splitlines())
        self.assertEqual(fields["name"], "unveil")  # must match the folder name
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertNotIn(": ", fields["description"])  # would need quotes in YAML

    def test_guides_it_points_to_exist(self):
        text = read("skills", "unveil", "SKILL.md")
        guides = set(re.findall(r"guides/\w+\.md", text))
        self.assertEqual(guides, {"guides/SETUP.md", "guides/START.md"})
        for g in guides:
            self.assertTrue(os.path.isfile(os.path.join(ROOT, g)), g)

    def test_every_start_sentence_has_the_full_address(self):
        full = "https://github.com/breaktheready/unveil"
        for page in ("README.md", "README.ko.md", "docs/windows.md", "docs/windows.ko.md",
                     "docs/run-it-yourself.md", "docs/run-it-yourself.ko.md"):
            text = read(*page.split("/"))
            self.assertIn(full, text, page)
            # No bare address a person might copy without the https://
            self.assertEqual(text.count("github.com/breaktheready/unveil"),
                             text.count(full), page)


if __name__ == "__main__":
    unittest.main()
