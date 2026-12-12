"""Tests for checks/show.py: the optional short video step."""
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import scan  # noqa: E402
import show  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"

# Built from pieces so this file itself doesn't look like it holds keys.
FAKE_OPENAI = "sk-" + "proj-" + "TESTonly" + "q9W3" * 6
FAKE_HOME = "/Users" + "/mina/"


def run(*argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = show.main(list(argv))
    return code, out.getvalue() + err.getvalue()


def git(cwd, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env=env)


class ShowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.copy = os.path.join(self.tmp, "app")
        os.makedirs(os.path.join(self.copy, "src"))
        self.write("README.md", "# Tiny App\n\nCounts things nicely.\n\nRun `python3 src/app.py` to try it.\n")
        self.write("src/app.py", 'import os\nKEY = os.environ["OPENAI_API_KEY"]\nprint("hi")\n')

    def tearDown(self):
        scan.remove_tree(self.tmp)

    def write(self, rel, text, root=None):
        path = os.path.join(root or self.copy, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def commit(self):
        git(self.copy, "init", "-q", "--template=")
        git(self.copy, "add", "-A")
        git(self.copy, "commit", "-q", "-m", "Initial public release")

    def test_tape_uses_readme_command_and_fake_values(self):
        code, out = run("tape", self.copy)
        self.assertEqual(code, 0, out)
        tape_path = os.path.join(self.copy + "-show", "demo.tape")
        with open(tape_path, encoding="utf-8") as f:
            tape = f.read()
        self.assertIn('Type "python3 src/app.py"', tape)
        self.assertIn("OPENAI_API_KEY=" + show.FAKE_VALUE, tape)
        self.assertIn('Output "%s"' % os.path.join(self.copy + "-show", "demo.gif"), tape)
        self.assertIn("mktemp -d", tape)  # records in a throwaway copy
        self.assertIn("OPENAI_API_KEY", out)
        # The script we write passes our own check.
        code, out = run("check", tape_path)
        self.assertEqual(code, 0, out)

    def test_tape_never_goes_inside_the_copy(self):
        code, out = run("tape", self.copy, "--out", os.path.join(self.copy, "video"))
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.copy, "video")))

    def test_tape_asks_when_it_cannot_find_a_command(self):
        self.write("README.md", "# Tiny App\n\nCounts things.\n")
        code, out = run("tape", self.copy)
        self.assertEqual(code, 2)
        self.assertIn("--run", out)

    def test_check_finds_keys_paths_and_risky_commands(self):
        script = self.write("demo.tape", "\n".join([
            "Hide",
            'Type "cd %sprojects/app"' % FAKE_HOME,  # hidden: path isn't on screen
            "Show",
            'Type "export OPENAI_API_KEY=%s"' % FAKE_OPENAI,
            'Type "cat .env"',
            'Type "ls %sDocuments"' % FAKE_HOME,
            'Type "printenv"',
            'Type "git log"',
        ]), root=self.tmp)
        code, out = run("check", script)
        self.assertEqual(code, 1, out)
        self.assertNotIn(FAKE_OPENAI, out)  # masked
        self.assertIn("OpenAI API key", out)
        self.assertIn("shows a .env file", out)
        self.assertIn("prints all your settings", out)
        self.assertIn("names and emails", out)
        self.assertIn("demo.tape:6", out)  # the shown path, not the hidden one
        self.assertNotIn("demo.tape:2", out)

    def test_check_plain_script_counts_every_line(self):
        script = self.write("demo.sh", "echo $OPENAI_API_KEY\n", root=self.tmp)
        code, out = run("check", script)
        self.assertEqual(code, 1)
        self.assertIn("prints a secret value", out)

    def test_add_needs_watching_first(self):
        self.commit()
        gif = self.write("v/demo.gif", "GIF89a", root=self.tmp)
        code, out = run("add", self.copy, "--video", gif)
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.copy, "docs")))

    def test_add_puts_video_in_readme_and_keeps_one_commit(self):
        self.commit()
        gif = self.write("v/demo.gif", "GIF89a", root=self.tmp)
        mp4 = self.write("v/demo.mp4", "mp4", root=self.tmp)
        code, out = run("add", self.copy, "--video", gif, "--video", mp4, "--i-watched-it")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.copy, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        self.assertIn('<a href="docs/demo/demo.mp4"><img src="docs/demo/demo.gif"', readme)
        # Under the first paragraph, so the card still reads the same first line.
        self.assertLess(readme.index("Counts things nicely."), readme.index("docs/demo/demo.gif"))
        self.assertLess(readme.index("docs/demo/demo.gif"), readme.index("Run `python3"))
        count = subprocess.run(["git", "rev-list", "--count", "--all"], cwd=self.copy,
                               capture_output=True, text=True).stdout.strip()
        self.assertEqual(count, "1")
        status = subprocess.run(["git", "status", "--porcelain"], cwd=self.copy,
                                capture_output=True, text=True).stdout.strip()
        self.assertEqual(status, "")
        import card
        self.assertEqual(card.title_and_line(os.path.join(self.copy, "README.md")),
                         ("Tiny App", "Counts things nicely."))

    def test_add_leaves_run_leftovers_out(self):
        self.commit()
        # The publish step tells the copy to overlook these; running the app makes them.
        os.makedirs(os.path.join(self.copy, ".git", "info"), exist_ok=True)
        with open(os.path.join(self.copy, ".git", "info", "exclude"), "a", encoding="utf-8") as f:
            f.write("__pycache__/\n")
        self.write("src/__pycache__/app.cpython-312.pyc", "x")
        gif = self.write("v/demo.gif", "GIF89a", root=self.tmp)
        code, out = run("add", self.copy, "--video", gif, "--i-watched-it")
        self.assertEqual(code, 0, out)
        files = subprocess.run(["git", "ls-files"], cwd=self.copy,
                               capture_output=True, text=True).stdout.split()
        self.assertIn("docs/demo/demo.gif", files)
        self.assertIn("README.md", files)
        self.assertFalse(any("__pycache__" in f for f in files), files)

    def test_tape_reads_a_fenced_run_block(self):
        self.write("README.md", "# Tiny App\n\nCounts things.\n\n```bash\n$ pip install -r req.txt\n"
                   "$ python3 src/app.py --demo\n```\n")
        self.assertEqual(show.guess_commands(self.copy), ["python3 src/app.py --demo"])

    def test_picture_words_follow_the_readme_language(self):
        self.commit()
        gif = self.write("v/demo.gif", "GIF89a", root=self.tmp)
        code, out = run("add", self.copy, "--video", gif, "--i-watched-it", "--lang", "ko")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.copy, "README.md"), encoding="utf-8") as f:
            readme = f.read()
        self.assertIn('alt="A short video of Tiny App', readme)
        self.assertNotIn("짧은 소개", readme)

    def test_add_refuses_a_copy_with_changes(self):
        self.commit()
        self.write("extra.txt", "x")
        gif = self.write("v/demo.gif", "GIF89a", root=self.tmp)
        code, out = run("add", self.copy, "--video", gif, "--i-watched-it")
        self.assertEqual(code, 2)

    def test_korean_words(self):
        code, out = run("tape", self.copy, "--lang", "ko")
        self.assertEqual(code, 0)
        self.assertIn("영상 대본을 만들었어요", out)


if __name__ == "__main__":
    unittest.main()
