"""The check before each push, tried with real `git push` to a folder on this computer."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import prepush  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402

FAKE_GH = "ghp" + "_" + "A1b2C3d4" * 5
FAKE_GH_2 = "gho" + "_" + "Z9y8X7w6" * 6
HOME_SERVER = "192.168." + "0.12"


def hooks_off():
    """True where git is set up to never run a project's own hooks."""
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "init", "-q", tmp], check=True, capture_output=True)
        return bool(prepush.hooks_elsewhere(tmp))


class PushTest(unittest.TestCase):
    """The hook goes in a folder next to the project, and each push names that folder. That
    keeps this computer's own hook settings out of it; what git runs is the same file."""

    def setUp(self):
        self.tmp = os.path.join(tempfile.mkdtemp(), "my work")  # a space, like many real folders
        os.makedirs(self.tmp)
        self.addCleanup(scan.remove_tree, os.path.dirname(self.tmp))
        env = mock.patch.dict(os.environ, {
            "GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "T",
            "GIT_COMMITTER_EMAIL": "t@example.com", "UNVEIL_LANG": "en"})
        env.start()
        self.addCleanup(env.stop)
        self.root = os.path.join(self.tmp, "app")
        self.online = os.path.join(self.tmp, "online.git")
        self.hooks = os.path.join(self.tmp, "hooks")
        self.hook = os.path.join(self.hooks, "pre-push")
        for patch in (mock.patch.object(prepush, "hook_file", return_value=self.hook),
                      mock.patch.object(prepush, "hooks_elsewhere", return_value="")):
            patch.start()
            self.addCleanup(patch.stop)
        subprocess.run(["git", "init", "-q", "--bare", self.online], check=True, capture_output=True)
        subprocess.run(["git", "init", "-q", self.root], check=True, capture_output=True)
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        self.git("remote", "add", "origin", self.online)

    def git(self, *args):
        r = subprocess.run(["git", "-C", self.root] + list(args), capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def commit(self, files, msg="c"):
        for rel, text in files.items():
            path = os.path.join(self.root, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(text if isinstance(text, bytes) else text.encode("utf-8"))
        self.git("add", "-A", "--force")
        self.git("commit", "-q", "--allow-empty", "-m", msg)

    def push(self, *args, **extra):
        r = subprocess.run(["git", "-C", self.root, "-c", "core.hooksPath=" + self.hooks.replace(os.sep, "/"), "push"]
                           + (list(args) or ["origin", "main"]), capture_output=True, text=True, encoding="utf-8",
                           env=dict(os.environ, **extra))
        return r.returncode, r.stdout + r.stderr

    def online_refs(self):
        return subprocess.run(["git", "-C", self.online, "for-each-ref", "--format=%(refname)"],
                              capture_output=True, text=True).stdout.split()

    def tool(self, *argv):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = prepush.main(list(argv))
        return code, out.getvalue() + err.getvalue()

    def install(self, *extra):
        code, out = self.tool("install", self.root, *extra)
        self.assertEqual(code, 0, out)
        return out

    def test_a_push_with_nothing_private_goes_out(self):
        self.commit({"main.py": "print('hi')\n"})
        self.install()
        code, out = self.push()
        self.assertEqual(code, 0, out)
        self.assertIn("nothing that looks private", out)
        self.assertEqual(self.online_refs(), ["refs/heads/main"])

    def test_a_key_stops_the_push_and_stays_hidden(self):
        self.commit({"src/a.py": "x = 1\nT = '%s'\n" % FAKE_GH})
        self.install()
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertEqual(self.online_refs(), [])
        self.assertIn("I held this push back. One thing", out)
        self.assertIn("src/a.py:2", out)
        self.assertIn("git commit --amend", out)
        self.assertNotIn(FAKE_GH, out)
        self.assertNotIn(FAKE_GH[4:16], out)

    def test_it_says_so_in_korean_too(self):
        self.commit({"src/a.py": "T = '%s'\n" % FAKE_GH, "notes.md": HOME_SERVER + "\n"})
        self.install("--lang", "ko")
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("이번 푸시를 잠깐 멈췄어요. 먼저 볼 것이 2개 있어요.", out)
        self.assertIn("GitHub 토큰", out)
        self.assertIn("키나 비밀번호를 파일에서 빼 주세요: src/a.py:1", out)
        self.assertIn("private-ip:notes.md", out)
        self.assertNotIn(FAKE_GH, out)

    def test_an_old_version_and_an_env_file_would_go_out_so_they_count(self):
        # scan.py forgives both, because the clean copy leaves them behind. A push doesn't.
        self.commit({"a.py": "T = '%s'\n" % FAKE_GH, ".env": "X=1\n"})
        self.commit({"a.py": "T = None\n"}, "remove the key")
        self.install()
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("(only in an old version)", out)
        self.assertIn("git rm --cached .env", out)
        self.assertIn("aren't pushed yet", out)
        self.assertNotIn("git commit --amend", out)

    def test_the_steps_it_gives_really_work(self):
        self.commit({"a.py": "T = '%s'\n" % FAKE_GH, ".env": "X=1\n", "notes.md": HOME_SERVER + "\n"})
        self.install()
        _, out = self.push()
        with open(os.path.join(self.root, "a.py"), "w") as f:
            f.write("T = None\n")
        self.git("rm", "-q", "--cached", ".env")
        with open(os.path.join(self.root, ".unveilignore"), "w") as f:
            f.write(re.search(r"private-ip:\S+", out).group(0) + "\n")
        self.git("add", "-u")
        self.git("commit", "-q", "--amend", "--no-edit")
        code, out = self.push()
        self.assertEqual(code, 0, out)
        self.assertTrue(os.path.exists(os.path.join(self.root, ".env")))

    def test_only_what_the_push_adds_is_checked(self):
        self.commit({"old.md": HOME_SERVER + "\n"})
        self.assertEqual(self.push()[0], 0)  # before there was a hook
        self.install()
        self.commit({"new.md": "hello\n"})
        self.assertEqual(self.push()[0], 0)
        self.commit({"new.py": "T = '%s'\n" % FAKE_GH})
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("new.py:1", out)
        self.assertNotIn("old.md", out)

    def test_a_different_address_gets_the_whole_history_checked(self):
        self.commit({"old.py": "T = '%s'\n" % FAKE_GH})
        self.assertEqual(self.push()[0], 0)
        self.install()
        other = os.path.join(self.tmp, "other.git")
        subprocess.run(["git", "init", "-q", "--bare", other], check=True, capture_output=True)
        self.assertNotEqual(self.push(other, "main")[0], 0)

    def test_a_key_added_only_in_a_merge_is_found_and_merged_in_work_is_not_repeated(self):
        self.commit({"a.md": "a\n"})
        self.commit({"old.md": HOME_SERVER + "\n"})
        self.assertEqual(self.push()[0], 0)
        self.git("checkout", "-q", "-b", "side", "HEAD~1")
        self.commit({"b.md": "b\n"})
        self.install()
        self.git("merge", "-q", "--no-commit", "main")
        self.commit({"c.py": "T = '%s'\n" % FAKE_GH}, "merge")
        code, out = self.push("origin", "side")
        self.assertNotEqual(code, 0)
        self.assertIn("c.py:1", out)
        self.assertNotIn("old.md", out)

    def test_every_branch_and_tag_in_one_push_is_checked(self):
        self.commit({"a.md": "a\n"})
        self.git("checkout", "-q", "-b", "side")
        self.commit({"b.py": "T = '%s'\n" % FAKE_GH_2})
        self.git("tag", "-a", "v1", "-m", "v1")
        self.git("checkout", "-q", "main")
        self.install()
        self.assertEqual(self.push("origin", "main")[0], 0)
        self.assertNotEqual(self.push("origin", "main", "side")[0], 0)
        self.assertNotEqual(self.push("origin", "v1")[0], 0)

    def test_deleting_a_branch_is_fine(self):
        self.commit({"a.py": "T = '%s'\n" % FAKE_GH})
        self.assertEqual(self.push("origin", "main", "main:other")[0], 0)
        self.install()
        code, out = self.push("origin", "--delete", "other")
        self.assertEqual(code, 0, out)

    def test_the_saved_version_counts_not_the_file_on_disk(self):
        self.commit({"a.py": "T = '%s'\n" % FAKE_GH})
        with open(os.path.join(self.root, "a.py"), "w") as f:
            f.write("T = None\n")  # fixed, but not committed
        self.install()
        self.assertNotEqual(self.push()[0], 0)

    def test_korean_file_names_and_photos(self):
        jpeg = b"\xff\xd8\xff\xe1\x00\x20Exif\x00\x00MM\x00\x2a" + b"\x88\x25" + b"\x00" * 20
        self.commit({"사진/집.jpg": jpeg, "메모 1.md": HOME_SERVER + "\n"})
        self.install("--lang", "ko")
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("사진/집.jpg", out)
        self.assertIn("메모 1.md:1", out)

    def test_files_too_big_to_open_are_named_but_dont_stop_the_push(self):
        self.commit({"clip.mp4": b"\0" * (scan.MAX_FILE_BYTES + 1), "a.md": "a\n"})
        self.install()
        code, out = self.push()
        self.assertEqual(code, 0, out)
        self.assertIn("clip.mp4", out)
        self.assertIn("the rest of what this push sends", out)

    def test_a_push_it_cant_look_at_is_held_back(self):
        self.commit({"a.md": "a\n"})
        out = StringIO()
        with mock.patch.object(prepush, "git_bytes", side_effect=prepush.GitError("odd")), \
                mock.patch.object(prepush.sys, "stdin", mock.Mock(buffer=mock.Mock(read=lambda: b""))), \
                mock.patch.object(prepush, "check", side_effect=prepush.GitError("odd")), redirect_stderr(out):
            self.assertEqual(prepush.run(["origin"], "en"), 2)
        self.assertIn("held it back to be safe", out.getvalue())

    def test_when_unveil_is_gone_the_push_stops_and_says_why(self):
        self.commit({"a.md": "a\n"})
        with mock.patch.object(prepush, "__file__", os.path.join(self.tmp, "gone", "prepush.py")):
            self.install()
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("its check couldn't start", out)
        self.assertIn("확인을 시작하지 못했어요", out)

    def test_a_moved_python_is_found_again(self):
        self.commit({"a.md": "a\n"})
        with mock.patch.object(prepush.sys, "executable", os.path.join(self.tmp, "no-python-here")):
            self.install()
        if not any(prepush.words.shutil.which(p) for p in ("python3", "py", "python")):
            self.skipTest("no Python by name on this computer")
        code, out = self.push()
        self.assertEqual(code, 0, out)

    # -------------------------------------------------------- installing, and hooks that were there first

    def own_hook(self, body='cat > "$(dirname "$0")/seen"\nprintf "%s" "$1" > "$(dirname "$0")/name"\n'):
        os.makedirs(self.hooks, exist_ok=True)
        text = "#!/bin/sh\n" + body
        with open(self.hook, "w", newline="\n") as f:
            f.write(text)
        os.chmod(self.hook, 0o755)
        return text

    def read(self, name="pre-push"):
        with open(os.path.join(self.hooks, name), encoding="utf-8", newline="") as f:
            return f.read()

    def test_a_hook_that_was_there_is_never_touched_without_asking(self):
        text = self.own_hook()
        code, out = self.tool("install", self.root)
        self.assertEqual(code, 2)
        self.assertIn("I changed nothing", out)
        self.assertIn("--keep-mine", out)
        self.assertEqual(self.read(), text)
        self.assertEqual(os.listdir(self.hooks), ["pre-push"])

    def test_both_hooks_run_and_taking_ours_out_puts_the_old_one_back(self):
        text = self.own_hook()
        self.commit({"a.md": "a\n"})
        self.install("--keep-mine")
        self.install()  # a second time changes nothing about the old one
        self.assertEqual(self.read(prepush.MINE), text)
        code, out = self.push()
        self.assertEqual(code, 0, out)
        self.assertIn("refs/heads/main", self.read("seen"))
        self.assertEqual(self.read("name"), "origin")
        code, _ = self.tool("remove", self.root)
        self.assertEqual((code, self.read()), (0, text))
        self.assertFalse(os.path.exists(os.path.join(self.hooks, prepush.MINE)))

    def test_the_old_hook_can_still_stop_a_push(self):
        self.own_hook("echo not today >&2\nexit 1\n")
        self.commit({"a.md": "a\n"})
        self.install("--keep-mine")
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("not today", out)

    def test_a_hook_someone_added_to_is_left_alone(self):
        self.install()
        with open(self.hook, "a", encoding="utf-8", newline="\n") as f:
            f.write("echo mine\n")
        before = self.read()
        for action in ("install", "remove"):
            code, out = self.tool(action, self.root)
            self.assertEqual(code, 2)
            self.assertIn("left it alone", out)
        self.assertEqual(self.read(), before)

    def test_a_second_set_aside_hook_is_not_overwritten(self):
        self.own_hook()
        with open(os.path.join(self.hooks, prepush.MINE), "w") as f:
            f.write("older\n")
        code, _ = self.tool("install", self.root, "--keep-mine")
        self.assertEqual((code, self.read(prepush.MINE)), (2, "older\n"))

    def test_taking_it_out(self):
        self.install()
        code, _ = self.tool("remove", self.root)
        self.assertEqual((code, os.listdir(self.hooks)), (0, []))
        self.assertIn("Nothing to take out", self.tool("remove", self.root)[1])

    def test_hooks_kept_elsewhere_get_a_line_to_add_instead(self):
        with mock.patch.object(prepush, "hooks_elsewhere", return_value=".husky/_"):
            code, out = self.tool("install", self.root)
        self.assertEqual(code, 2)
        self.assertIn(".husky/_", out)
        line = next(l.strip() for l in out.splitlines() if "prepush.py" in l)
        self.assertFalse(os.path.exists(self.hook))
        # The line it gives does the job in a hook of someone's own.
        self.own_hook(line + "\n")
        self.commit({"a.py": "T = '%s'\n" % FAKE_GH})
        code, out = self.push()
        self.assertNotEqual(code, 0)
        self.assertIn("a.py:1", out)

    def test_hooks_switched_off_by_the_ai_tool_are_left_off(self):
        with mock.patch.object(prepush, "hooks_elsewhere", return_value="/dev/null"):
            code, out = self.tool("install", self.root)
        self.assertEqual(code, 2)
        self.assertIn("in your own terminal", out)
        self.assertFalse(os.path.exists(self.hook))

    def test_only_the_top_folder_of_a_git_project(self):
        sub = os.path.join(self.root, "src")
        os.makedirs(sub)
        for folder in (sub, self.tmp):
            code, out = self.tool("install", folder)
            self.assertEqual(code, 2)
            self.assertIn("top folder of a git project", out)
        self.assertEqual(self.tool("install")[0], 2)


class UsualPlaceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(scan.remove_tree, self.tmp)
        subprocess.run(["git", "init", "-q", self.tmp], check=True, capture_output=True)

    def test_the_hook_goes_where_git_looks(self):
        self.assertTrue(scan.same_path(prepush.hook_file(self.tmp),
                                       os.path.join(self.tmp, ".git", "hooks", "pre-push")))

    @unittest.skipIf(hooks_off(), "git is set up to never run a project's own hooks here")
    def test_installed_for_real_it_stops_a_push(self):
        online = os.path.join(self.tmp, "online.git")
        subprocess.run(["git", "init", "-q", "--bare", online], check=True, capture_output=True)
        with open(os.path.join(self.tmp, "a.py"), "w") as f:
            f.write("T = '%s'\n" % FAKE_GH)
        env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
                   GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
        for args in (["add", "a.py"], ["commit", "-q", "-m", "c"]):
            subprocess.run(["git", "-C", self.tmp] + args, check=True, capture_output=True, env=env)
        with redirect_stdout(StringIO()):
            self.assertEqual(prepush.main(["install", self.tmp, "--lang", "en"]), 0)
        r = subprocess.run(["git", "-C", self.tmp, "push", online, "HEAD:refs/heads/main"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("I held this push back", r.stdout + r.stderr)
        self.assertNotIn(FAKE_GH, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
