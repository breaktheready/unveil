"""Tests for checks/publish.py. Fake secrets are built at runtime."""
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import publish  # noqa: E402
import scan  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"

FAKE_GH = "ghp" + "_" + "Z9y8X7w6" * 5


def sh(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout


def run(*argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = publish.main(list(argv))
    return code, out.getvalue() + err.getvalue()


def snapshot(root):
    """Hash of every file under root, including .git, so any change shows up."""
    h = {}
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            with open(p, "rb") as f:
                h[os.path.relpath(p, root)] = hashlib.sha256(f.read()).hexdigest()
    return h


class PublishTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.src = os.path.join(self.tmp.name, "src")
        self.out = os.path.join(self.tmp.name, "public")
        os.makedirs(self.src)
        sh(self.src, "git", "init", "-q")
        sh(self.src, "git", "config", "user.email", "t@example.com")
        sh(self.src, "git", "config", "user.name", "t")
        self.write("main.py", "print('hi')\n")
        self.write("README.md", "# demo\n")
        self.write("lib/util.py", "X = 1\n")
        self.commit("one")
        self.write("lib/util.py", "X = 2\n")
        self.commit("two")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        p = os.path.join(self.src, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)

    def commit(self, msg):
        sh(self.src, "git", "add", "-A", "--force")
        sh(self.src, "git", "commit", "-q", "-m", msg)

    def publish(self, *extra):
        return run(self.src, self.out, "--author-name", "Pub", "--author-email",
                   "pub@users.noreply.github.com", *extra)

    def published(self):
        return set(sh(self.out, "git", "ls-files").split())

    def test_kit_folder_is_left_out(self):
        self.write(".unveil/guides/START.md", "kit\n")
        self.commit("kit tracked by mistake")
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertFalse(any(p.startswith(".unveil") for p in self.published()))

    def test_source_untouched(self):
        before = snapshot(self.src)
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertEqual(snapshot(self.src), before)

    def test_exactly_one_commit_no_source_history(self):
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertEqual(sh(self.out, "git", "rev-list", "--count", "--all").strip(), "1")
        self.assertEqual(sh(self.out, "git", "log", "--format=%an <%ae>").strip(),
                         "Pub <pub@users.noreply.github.com>")
        self.assertEqual(self.published(), {"main.py", "README.md", "lib/util.py"})
        self.assertEqual(sh(self.out, "git", "status", "--porcelain").strip(), "")

    def test_denylisted_and_untracked_files_excluded(self):
        self.write(".env", "X=1\n")
        self.write("certs/server.pem", "not a real key\n")
        self.write("data/app.sqlite", "x")
        self.write("node_modules/pkg/index.js", "x")
        self.write(".DS_Store", "x")
        self.write("id_rsa.pub", "x")
        self.write(".env.example", "API_KEY=\n")
        self.commit("risky files")  # force-added, so they are tracked
        self.write(".gitignore", "build/\n")
        self.commit("ignore")
        self.write("build/out.js", "x")  # ignored, untracked
        self.write("notes.txt", "x")  # untracked
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        got = self.published()
        for bad in [".env", "certs/server.pem", "data/app.sqlite", "node_modules/pkg/index.js",
                    ".DS_Store", "id_rsa.pub", "build/out.js", "notes.txt"]:
            self.assertNotIn(bad, got)
        self.assertIn(".env.example", got)
        self.assertIn(".gitignore", got)
        self.assertIn(".env  -- always left out: environment file", out)
        self.assertIn("6 files left out", out)
        self.assertIn("notes.txt", out)
        self.assertIn("git add", out)

    def test_one_untracked_file_reads_right_and_unveilignore_is_not_listed(self):
        self.write(".unveilignore", "private-ip:notes.md\n")  # the kit's notes, never shared
        self.write("notes.txt", "x")  # untracked
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertIn("1 other file or folder that git doesn't keep track of stays on your computer", out)
        self.assertNotIn(".unveilignore", out.split("In short:")[1])

    def test_user_deny_and_allow_lists(self):
        deny = os.path.join(self.tmp.name, "deny.txt")
        with open(deny, "w") as f:
            f.write("# comment\nlib/\n")
        code, out = self.publish("--deny", deny)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.published(), {"main.py", "README.md"})

        allow = os.path.join(self.tmp.name, "allow.txt")
        with open(allow, "w") as f:
            f.write("*.md\n")
        out2 = os.path.join(self.tmp.name, "public2")
        code, out = run(self.src, out2, "--allow", allow, "--author-name", "P",
                        "--author-email", "p@example.com")
        self.assertEqual(code, 0, out)
        self.assertEqual(set(sh(out2, "git", "ls-files").split()), {"README.md"})

    def test_missing_leave_out_list_gets_plain_words(self):
        code, out = self.publish("--deny", os.path.join(self.tmp.name, "nope.txt"))
        self.assertEqual(code, 2)
        self.assertIn("leave-out list", out)
        self.assertFalse(os.path.exists(self.out))

    def test_planted_secret_blocks_publish(self):
        self.write("config.py", "TOKEN = '%s'\n" % FAKE_GH)
        self.commit("oops")
        code, out = self.publish()
        self.assertEqual(code, 1)
        self.assertIn("github-token", out)
        self.assertNotIn(FAKE_GH, out)
        self.assertFalse(os.path.exists(self.out))
        self.assertFalse(os.path.exists(self.out + ".PUBLISH_MANIFEST.txt"))

    def test_secret_only_in_history_does_not_block(self):
        self.write("config.py", "TOKEN = '%s'\n" % FAKE_GH)
        self.commit("oops")
        self.write("config.py", "TOKEN = None\n")
        self.commit("fix")
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        log = sh(self.out, "git", "log", "-p", "--all")
        self.assertNotIn(FAKE_GH, log)

    def test_files_too_big_to_check_are_named(self):
        self.write("clip.mp4", "\0" * (scan.MAX_FILE_BYTES + 1))
        self.commit("video")
        for extra in (("--dry-run",), ()):
            code, out = self.publish(*extra)
            self.assertEqual(code, 0, out)
            self.assertIn("Too big for me to open", out)
            self.assertIn("big-file:clip.mp4", out)

    def test_dry_run_writes_nothing(self):
        before = snapshot(self.src)
        listing = set(os.listdir(self.tmp.name))
        code, out = self.publish("--dry-run")
        self.assertEqual(code, 0, out)
        self.assertIn("Dry run: nothing was written.", out)
        self.assertIn("main.py", out)
        self.assertEqual(set(os.listdir(self.tmp.name)), listing)
        self.assertEqual(snapshot(self.src), before)

    def test_korean_list_and_home_shown_as_tilde(self):
        # Windows finds the home folder through USERPROFILE, Mac and Linux through HOME.
        with mock.patch.dict(os.environ, {"HOME": self.tmp.name, "USERPROFILE": self.tmp.name}):
            code, out = self.publish("--dry-run", "--lang", "ko")
        self.assertEqual(code, 0, out)
        self.assertIn("사본에 들어가는 파일", out)
        self.assertIn("내 프로젝트: ~/src", out)
        self.assertNotIn(self.tmp.name, out)
        self.assertNotIn("Files", out)

    def test_manifest_outside_copy(self):
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        manifest = self.out + ".PUBLISH_MANIFEST.txt"
        self.assertTrue(os.path.isfile(manifest))
        self.assertNotIn("PUBLISH_MANIFEST.txt", " ".join(os.listdir(self.out)))
        with open(manifest) as f:
            text = f.read()
        self.assertIn("3 files", text)

    def test_refuses_nonempty_output_and_output_inside_source(self):
        os.makedirs(self.out)
        with open(os.path.join(self.out, "x"), "w") as f:
            f.write("x")
        code, out = self.publish()
        self.assertEqual(code, 2)
        self.assertIn("already has things in it", out)
        code, out = run(self.src, os.path.join(self.src, "pub"), "--author-name", "a",
                        "--author-email", "a@example.com")
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.src, "pub")))

    def test_making_the_copy_again_needs_again_and_swaps_it(self):
        self.assertEqual(self.publish()[0], 0)
        self.write("README.md", "# Demo\n\nNow with a first sentence.\n")
        self.commit("better readme")
        code, out = self.publish()
        self.assertEqual(code, 2)
        self.assertIn("--again", out)
        code, out = self.publish("--again", "--dry-run")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.out, "README.md")) as f:
            self.assertEqual(f.read(), "# demo\n")
        code, out = self.publish("--again")
        self.assertEqual(code, 0, out)
        self.assertIn("swapped for this fresh one", out)
        with open(os.path.join(self.out, "README.md")) as f:
            self.assertIn("first sentence", f.read())
        self.assertEqual(sh(self.out, "git", "rev-list", "--count", "--all").strip(), "1")
        self.assertFalse(os.path.exists(self.out + ".unveil-new"))
        self.assertFalse(os.path.exists(self.out + "-earlier"))

    def test_again_keeps_a_hand_changed_copy_aside(self):
        self.assertEqual(self.publish()[0], 0)
        with open(os.path.join(self.out, "main.py"), "w") as f:
            f.write("print('edited in the copy')\n")
        code, out = self.publish("--again")
        self.assertEqual(code, 0, out)
        self.assertIn("public-earlier", out)
        with open(os.path.join(self.out + "-earlier", "main.py")) as f:
            self.assertIn("edited in the copy", f.read())
        with open(os.path.join(self.out, "main.py")) as f:
            self.assertEqual(f.read(), "print('hi')\n")

    def test_again_keeps_aside_a_copy_with_a_hidden_env_but_not_one_just_run(self):
        self.assertEqual(self.publish()[0], 0)
        os.makedirs(os.path.join(self.out, "__pycache__"))
        with open(os.path.join(self.out, "__pycache__", "main.cpython.pyc"), "w") as f:
            f.write("x")
        code, out = self.publish("--again")
        self.assertEqual(code, 0, out)
        self.assertFalse(os.path.exists(self.out + "-earlier"))
        # An ignored file: git status alone wouldn't list it.
        with open(os.path.join(self.out, ".git", "info", "exclude"), "a") as f:
            f.write(".env\n")
        with open(os.path.join(self.out, ".env"), "w") as f:
            f.write("MY_KEY=real\n")
        code, out = self.publish("--again")
        self.assertEqual(code, 0, out)
        self.assertTrue(os.path.exists(os.path.join(self.out + "-earlier", ".env")))

    def test_ctrl_c_while_making_it_again_leaves_the_old_copy(self):
        self.assertEqual(self.publish()[0], 0)
        before = snapshot(self.out)
        with mock.patch.object(publish, "make_commit", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.publish("--again")
        self.assertEqual(snapshot(self.out), before)
        self.assertFalse(os.path.exists(self.out + ".unveil-new"))

    def test_a_failed_swap_puts_the_old_copy_back(self):
        self.assertEqual(self.publish()[0], 0)
        before = snapshot(self.out)
        real_rename = os.rename

        def rename(a, b):
            if a.endswith(".unveil-new"):
                raise OSError("in use")
            return real_rename(a, b)
        with mock.patch.object(publish.os, "rename", side_effect=rename):
            code, out = self.publish("--again")
        self.assertEqual(code, 2)
        self.assertEqual(snapshot(self.out), before)
        self.assertFalse(os.path.exists(self.out + ".unveil-new"))
        self.assertFalse(os.path.exists(self.out + ".unveil-old"))

    def test_again_leaves_other_folders_and_online_copies_alone(self):
        os.makedirs(self.out)
        with open(os.path.join(self.out, "mine.txt"), "w") as f:
            f.write("someone else's\n")
        before = snapshot(self.out)
        code, out = self.publish("--again")
        self.assertEqual(code, 2)
        self.assertIn("left it alone", out)
        self.assertEqual(snapshot(self.out), before)
        scan.remove_tree(self.out)
        self.assertEqual(self.publish()[0], 0)
        sh(self.out, "git", "remote", "add", "origin", "https://github.com/example/demo.git")
        before = snapshot(self.out)
        code, out = self.publish("--again")
        self.assertEqual(code, 2)
        self.assertIn("online address", out)
        self.assertEqual(snapshot(self.out), before)

    def test_symlink_not_followed(self):
        outside = os.path.join(self.tmp.name, "secret.txt")
        with open(outside, "w") as f:
            f.write("private\n")
        try:
            os.symlink(outside, os.path.join(self.src, "link.txt"))
        except OSError:
            self.skipTest("this Windows account can't make symlinks")
        self.commit("link")
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertNotIn("link.txt", self.published())
        self.assertIn("shortcut (link), not followed", out)

    def test_push_without_review_flag_refuses(self):
        self.assertEqual(self.publish()[0], 0)
        code, out = run(self.out, "--push", "https://github.com/me/demo.git")
        self.assertEqual(code, 2)
        self.assertIn("--i-reviewed-the-file-list", out)
        self.assertNotIn("git push", out)
        self.assertEqual(sh(self.out, "git", "remote").strip(), "")

    def test_push_with_review_flag_only_prints_commands(self):
        self.assertEqual(self.publish()[0], 0)
        code, out = run(self.out, "--push", "https://github.com/me/demo.git",
                        "--i-reviewed-the-file-list")
        self.assertEqual(code, 0, out)
        self.assertIn("git push -u origin main", out)
        self.assertIn("Nothing was pushed", out)
        self.assertEqual(sh(self.out, "git", "remote").strip(), "")

    def test_push_desktop_prints_desktop_steps(self):
        self.assertEqual(self.publish()[0], 0)
        code, out = run(self.out, "--push", "desktop", "--i-reviewed-the-file-list")
        self.assertEqual(code, 0, out)
        self.assertIn("GitHub Desktop", out)
        self.assertIn("Publish repository", out)
        self.assertNotIn("git push", out)
        self.assertEqual(sh(self.out, "git", "remote").strip(), "")

    def test_running_the_copy_is_not_a_change(self):
        self.assertEqual(self.publish()[0], 0)
        cache = os.path.join(self.out, "src", "__pycache__")
        os.makedirs(cache, exist_ok=True)
        with open(os.path.join(cache, "app.cpython-312.pyc"), "wb") as f:
            f.write(b"\0")
        with open(os.path.join(self.out, ".DS_Store"), "wb") as f:
            f.write(b"\0")
        code, out = run(self.out, "--push", "desktop", "--i-reviewed-the-file-list")
        self.assertEqual(code, 0, out)

    def test_changed_file_in_copy_still_stops_push(self):
        self.assertEqual(self.publish()[0], 0)
        with open(os.path.join(self.out, "new.txt"), "w") as f:
            f.write("added after\n")
        code, out = run(self.out, "--push", "desktop", "--i-reviewed-the-file-list")
        self.assertEqual(code, 2)
        self.assertIn("Make it again", out)

    def test_push_refuses_url_with_credentials(self):
        self.assertEqual(self.publish()[0], 0)
        secret = "hunter" + "2hunter2"
        code, out = run(self.out, "--push", "https://me:%s@github.com/me/demo.git" % secret,
                        "--i-reviewed-the-file-list")
        self.assertEqual(code, 2)
        self.assertNotIn(secret, out)

    def test_push_refuses_repo_with_history(self):
        code, out = run(self.src, "--push", "https://github.com/me/demo.git",
                        "--i-reviewed-the-file-list")
        self.assertEqual(code, 2)
        self.assertIn("exactly one commit", out)


if __name__ == "__main__":
    unittest.main()
