"""Tests for checks/card.py."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import card  # noqa: E402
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
