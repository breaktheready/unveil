"""Tests for checks/where.py: picking up where the person left off."""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import license as lic  # noqa: E402
import practice  # noqa: E402
import publish  # noqa: E402
import scan  # noqa: E402
import where  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


def quiet(fn, argv):
    with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
        return fn(argv)


def run(*argv):
    out = StringIO()
    with redirect_stdout(out), redirect_stderr(StringIO()):
        code = where.main(list(argv))
    return code, out.getvalue()


class WhereTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.project = os.path.join(self.tmp, "unveil-practice")
        self.copy = os.path.join(self.tmp, "unveil-practice-public")
        quiet(practice.main, [self.project])

    def tearDown(self):
        scan.remove_tree(self.tmp)

    def settle(self):
        """The planted problems, handled the way the guides suggest."""
        with open(os.path.join(self.project, "src", "config.py"), "w") as f:
            f.write('import os\nAPI_KEY = os.environ["OPENAI_API_KEY"]\n')
        with open(os.path.join(self.tmp, "unveil-practice-leave-out.txt"), "w") as f:
            f.write("notes.md\n")

    def add_license(self):
        quiet(lic.main, ["write", self.project, "--pick", "mit", "--name", "Practice"])
        subprocess.run(["git", "-C", self.project, "add", "LICENSE"], check=True)

    def make_copy(self):
        code = quiet(publish.main, [self.project, self.copy, "--deny",
                                    os.path.join(self.tmp, "unveil-practice-leave-out.txt"),
                                    "--author-name", "Practice", "--author-email", "practice@example.com"])
        self.assertEqual(code, 0)

    def state(self):
        return where.look(os.path.abspath(self.project), scan.read_patterns(
            where.default_deny_file(os.path.abspath(self.project)) or os.devnull))

    def test_fresh_practice_starts_at_the_check(self):
        code, out = run(self.project)
        self.assertEqual(code, 0)
        self.assertIn("Where Receipt Buddy stands", out)
        self.assertIn("→ Check          3 things to look at", out)
        self.assertIn("Next: the check.", out)
        self.assertIn("Nothing has left your computer.", out)
        self.assertEqual(self.state()["guide"], "review.md")

    def test_steps_go_in_order_to_the_copy(self):
        self.settle()
        self.assertEqual(self.state()["next"], "license")
        with open(os.path.join(self.project, "LICENSE"), "w") as f:
            f.write("MIT License\n")
        # On disk but not added to git: the copy wouldn't take it yet.
        state = self.state()
        self.assertEqual(state["next"], "license")
        self.assertIn("git doesn't keep track of it yet", where.render(state))
        os.remove(os.path.join(self.project, "LICENSE"))
        self.add_license()
        self.assertEqual(self.state()["next"], "copy")

    def test_copy_then_online_then_hello(self):
        self.settle()
        self.add_license()
        self.make_copy()
        state = self.state()
        self.assertEqual(state["steps"]["copy"]["state"], "done")
        self.assertEqual(state["next"], "online")
        out = where.render(state)
        self.assertIn("✓ Clean copy     4 files", out)
        self.assertIn("put the copy online", out)

        remote = os.path.join(self.tmp, "remote.git")
        subprocess.run(["git", "init", "-q", "--bare", remote], check=True)
        subprocess.run(["git", "-C", self.copy, "remote", "add", "origin", remote], check=True)
        self.assertIn("not pushed yet", where.render(self.state()))
        subprocess.run(["git", "-C", self.copy, "push", "-q", "-u", "origin", "main"], check=True,
                       capture_output=True)
        state = self.state()
        self.assertEqual(state["next"], "hello")
        self.assertEqual(state["guide"], "share.md")
        self.assertNotIn("Nothing has left your computer.", where.render(state))

    def test_a_change_after_the_copy_means_making_it_again(self):
        self.settle()
        self.add_license()
        self.make_copy()
        later = time.time() + 60
        os.utime(os.path.join(self.project, "README.md"), (later, later))
        state = self.state()
        self.assertEqual(state["next"], "copy")
        self.assertIn("make the clean copy again", where.render(state))

    def test_korean(self):
        code, out = run(self.project, "--lang", "ko")
        self.assertIn("지금 여기까지 왔어요", out)
        self.assertIn("함께 볼 것 3개", out)

    def test_missing_folder(self):
        code, _ = run(os.path.join(self.tmp, "nope"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
