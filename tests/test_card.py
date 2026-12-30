"""Tests for checks/card.py."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from xml.etree import ElementTree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import card  # noqa: E402
import publish  # noqa: E402
import scan  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


def run(*argv):
    out = StringIO()
    with redirect_stdout(out):
        code = card.main(list(argv))
    return code, out.getvalue()


class CardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.copy = os.path.join(self.tmp, "my-app-public")
        os.makedirs(os.path.join(self.copy, ".git"))
        os.makedirs(os.path.join(self.copy, "src"))

    def tearDown(self):
        scan.remove_tree(self.tmp)

    def write(self, rel, text):
        with open(os.path.join(self.copy, rel), "w") as f:
            f.write(text)

    def test_running_the_app_in_the_copy_changes_no_count(self):
        repo = os.path.join(self.tmp, "real-copy")
        os.makedirs(os.path.join(repo, "src"))
        for rel in ("README.md", "src/app.py"):
            with open(os.path.join(repo, rel), "w") as f:
                f.write("x\n")
        env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "Initial public release"]):
            subprocess.run(["git", "-C", repo] + args, check=True, capture_output=True, env=env)
        os.makedirs(os.path.join(repo, "src", "__pycache__"))
        with open(os.path.join(repo, "src", "__pycache__", "app.cpython-312.pyc"), "w") as f:
            f.write("x")
        self.assertEqual(card.build(repo, None)["files"], 2)

    def test_a_project_with_history_is_not_called_fresh(self):
        repo = os.path.join(self.tmp, "the-project")
        os.makedirs(repo)
        env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
        subprocess.run(["git", "-C", repo, "init", "-q"], check=True, env=env)
        for i in range(3):
            with open(os.path.join(repo, "README.md"), "w") as f:
                f.write("# App\n\nVersion %d.\n" % i)
            subprocess.run(["git", "-C", repo, "add", "-A"], check=True, env=env)
            subprocess.run(["git", "-C", repo, "commit", "-q", "-m", str(i)], check=True, env=env)
        out = card.render(card.build(repo, None))
        self.assertNotIn("fresh history", out)
        self.assertIn("3 saved versions in its history", out)

    def test_full_card(self):
        self.write("README.md", '<p align="center"><img src="x.svg"></p>\n\n# Receipt Buddy\n\n'
                   "Turns **receipts** into a [monthly](x) summary. It runs offline.\n")
        self.write("LICENSE", "MIT License\n\nCopyright (c) 2026\n")
        self.write("src/app.py", "print(1)\n")
        self.write(".git/HEAD", "ref\n")
        with open(self.copy + ".PUBLISH_MANIFEST.txt", "w") as f:
            f.write("Files to publish:\n  1 B  README.md\n\nExcluded:\n  .env  -- denylist: .env (environment file)\n"
                    "  notes/a.md  -- your denylist\n\nSummary:\n  3 file(s)\n")
        code, out = run(self.copy)
        self.assertEqual(code, 0)
        self.assertIn("Receipt Buddy", out)
        self.assertIn("Turns receipts into a monthly summary.", out)
        self.assertNotIn("offline", out)
        self.assertIn("3 files · fresh history · MIT license", out)
        self.assertIn("Staying on your computer: .env, notes/a.md", out)
        self.assertNotIn("Want help", out)

    def test_reads_the_new_plain_and_korean_file_lists(self):
        for files, left, short in (("Files that go into the copy:", "Left out:", "In short:"),
                                   ("사본에 들어가는 파일:", "빠지는 것:", "정리하면:")):
            path = os.path.join(self.tmp, "m.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("%s\n  1 B  README.md\n\n%s\n  .env  -- x\n\n%s\n  1 file\n" % (files, left, short))
            self.assertEqual(card.read_manifest(path), (["README.md"], [".env"]))

    def test_missing_title_and_license_are_gently_named(self):
        self.write("main.py", "x = 1\n")
        code, out = run(self.copy)
        self.assertEqual(code, 0)
        self.assertIn("my-app-public", out)
        self.assertIn("Want help writing one", out)
        self.assertIn("no license yet", out)

    def test_cover_image_readme_uses_the_alt_text(self):
        with open(os.path.join(self.copy, "README.md"), "w") as f:
            f.write('<p align="center">\n  <img src="cover.svg" alt="Unveil: from your desk to the world" width="100%">\n</p>\n\n'
                    "You built something.\n\n## How it feels\n\nText.\n")
        self.assertEqual(card.title_and_line(os.path.join(self.copy, "README.md")),
                         ("Unveil", "From your desk to the world"))

    def test_json(self):
        self.write("README.md", "# A\n\nB is good.\n")
        _, out = run(self.copy, "--json")
        data = json.loads(out)
        self.assertEqual((data["title"], data["line"], data["files"]), ("A", "B is good.", 1))


class BadgeTest(unittest.TestCase):
    """The badge is only for a copy with nothing left to look at."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(scan.remove_tree, self.tmp)
        self.project = os.path.join(self.tmp, "app")
        self.copy = os.path.join(self.tmp, "app-public")
        os.makedirs(self.project)
        self.write("README.md", "# App\n\nIt works.\n")

    def write(self, rel, text):
        with open(os.path.join(self.project, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def make_copy(self, *extra):
        with redirect_stdout(StringIO()):
            code = publish.main([self.project, self.copy, "--author-name", "T", "--author-email", "t@example.com",
                                 "--lang", "en"] + list(extra))
        self.assertEqual(code, 0)

    def test_a_clean_copy_gets_a_badge_that_leads_to_unveil(self):
        self.make_copy()
        code, out = run(self.copy, "--badge")
        self.assertEqual(code, 0, out)
        self.assertIn("[![Unveiled ✓](https://img.shields.io/badge/Unveiled-%E2%9C%93-brightgreen)]"
                      "(https://github.com/breaktheready/unveil)", out)
        self.assertIn("doesn't promise the project is safe", out)
        self.assertEqual(sorted(os.listdir(self.project)), ["README.md"])  # nothing written without --save

    def test_the_picture_can_live_in_the_project_and_survives_the_next_copy(self):
        self.make_copy()
        code, out = run(self.copy, "--badge", "--save", self.project)
        self.assertEqual(code, 0, out)
        line = "[![Unveiled ✓](docs/unveiled.svg)](https://github.com/breaktheready/unveil)"
        self.assertIn(line, out)
        self.assertNotIn("shields.io", out)
        self.write("README.md", "# App\n\n%s\n\nIt works.\n" % line)
        self.make_copy("--again")
        self.assertTrue(os.path.isfile(os.path.join(self.copy, "docs", "unveiled.svg")))
        self.assertEqual(run(self.copy, "--badge")[0], 0)
        # The badge doesn't get in the way of the card's first sentence.
        self.assertEqual(card.build(self.copy, None)["line"], "It works.")

    def test_no_badge_while_anything_is_found_and_no_key_shown(self):
        key = "ghp" + "_" + "A1b2C3d4" * 5
        self.make_copy()
        with open(os.path.join(self.copy, "README.md"), "a") as f:
            f.write(key + "\n")
        code, out = run(self.copy, "--badge", "--save", self.project)
        self.assertEqual(code, 1)
        self.assertIn("still finds 1", out)
        self.assertNotIn("unveil)", out)
        self.assertNotIn(key, out)
        self.assertFalse(os.path.exists(os.path.join(self.project, "docs")))

    def test_old_versions_count_for_the_badge(self):
        env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
        subprocess.run(["git", "init", "-q", self.project], check=True, env=env)
        for text in ("ghp" + "_" + "A1b2C3d4" * 5, "clean"):
            self.write("a.md", text + "\n")
            for args in (["add", "-A"], ["commit", "-q", "-m", "c"]):
                subprocess.run(["git", "-C", self.project] + args, check=True, env=env)
        self.assertEqual(run(self.project, "--badge")[0], 1)

    def test_what_the_person_called_fine_stays_fine(self):
        self.write("contact.md", "hello" + "@acme-corp.io\n")
        self.write(".unveilignore", "email:contact.md\n")
        self.make_copy()
        self.assertFalse(os.path.exists(os.path.join(self.copy, ".unveilignore")))
        self.assertEqual(run(self.copy, "--badge")[0], 0)

    def test_files_nobody_opened_hold_the_badge_back(self):
        self.write("big.txt", "a line\n" * (scan.MAX_FILE_BYTES // 7 + 1))
        self.make_copy()
        code, out = run(self.copy, "--badge")
        self.assertEqual(code, 1)
        self.assertIn("big.txt", out)
        self.write(".unveilignore", "big-file:big.txt\n")
        self.assertEqual(run(self.copy, "--badge")[0], 0)

    def test_a_different_picture_with_that_name_is_left_alone(self):
        self.make_copy()
        os.makedirs(os.path.join(self.project, "docs"))
        self.write("docs/unveiled.svg", "mine")
        with redirect_stderr(StringIO()):
            self.assertEqual(run(self.copy, "--badge", "--save", self.project)[0], 2)
        with open(os.path.join(self.project, "docs", "unveiled.svg")) as f:
            self.assertEqual(f.read(), "mine")

    def test_the_picture_needs_nothing_from_the_internet(self):
        with open(card.BADGE_PICTURE, encoding="utf-8") as f:
            text = f.read()
        ElementTree.fromstring(text)
        self.assertEqual(re.findall(r"https?://[^\"' ]+", text), ["http://www.w3.org/2000/svg"])


class KoreanCardTest(unittest.TestCase):
    def test_korean_card(self):
        info = {"title": "Receipt Buddy", "has_title": True, "line": "Turns receipts into a summary.",
                "files": 3, "license": "MIT license", "left_behind": [".env"]}
        out = card.render(info, "ko")
        self.assertIn("공개하면 이렇게 보여요.", out)
        self.assertIn("파일 3개 · 새 기록으로 시작 · MIT 라이선스", out)
        self.assertIn("내 컴퓨터에 남는 것: .env", out)
        self.assertIn("Receipt Buddy", out)


if __name__ == "__main__":
    unittest.main()
