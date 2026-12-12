"""Things that work differently on Windows.

These run everywhere. On the Windows job in CI they also check the real thing:
backslash paths, git saying C:/ where Python says C:\\, Korean text through
an old code page, and files with Windows line endings.
"""
import codecs
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from unittest import mock

CHECKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checks")
sys.path.insert(0, CHECKS)
import license as lic  # noqa: E402
import scan  # noqa: E402
import share  # noqa: E402
import show  # noqa: E402
import words  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


def git(cwd, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.com")
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env=env)


def quiet(fn, *argv):
    out = StringIO()
    with redirect_stdout(out), redirect_stderr(out):
        code = fn(list(argv))
    return code, out.getvalue()


def read_windows_clipboard():
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32")
    user = ctypes.WinDLL("user32")
    user.OpenClipboard.argtypes = [wintypes.HWND]
    user.GetClipboardData.restype = wintypes.HANDLE
    kernel.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel.GlobalLock.restype = ctypes.c_void_p
    kernel.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    user.OpenClipboard(None)
    try:
        handle = user.GetClipboardData(13)
        where = kernel.GlobalLock(handle)
        try:
            return ctypes.wstring_at(where)
        finally:
            kernel.GlobalUnlock(handle)
    finally:
        user.CloseClipboard()


class WindowsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        scan.remove_tree(self.tmp)

    def write(self, rel, data, root=None):
        path = os.path.join(root or self.tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data.encode("utf-8") if isinstance(data, str) else data)
        return path

    # ---- language ----

    def test_korean_windows_picks_korean(self):
        env = {k: v for k, v in os.environ.items() if k not in ("UNVEIL_LANG", "LC_ALL", "LC_MESSAGES", "LANG")}
        cases = [(words.KOREAN_LANGID, 0x09, "ko"),   # Korean Windows, any region
                 (0x09, words.KOREAN_LANGID, "ko"),   # English Windows, region set to Korea
                 (0x09, 0x09, "en")]                  # English all the way
        for display, region, want in cases:
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sys, "platform", "win32"), \
                    mock.patch.object(words, "windows_language", return_value=display), \
                    mock.patch.object(words, "windows_region_language", return_value=region):
                self.assertEqual(words.pick(), want, (display, region))

    def test_git_bash_english_lang_still_gets_korean(self):
        # Git Bash sets LANG=en_US.UTF-8 by itself, even on a Korean computer.
        env = {k: v for k, v in os.environ.items() if k not in ("UNVEIL_LANG", "LC_ALL", "LC_MESSAGES")}
        env["LANG"] = "en_US.UTF-8"
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(sys, "platform", "win32"), \
                mock.patch.object(words, "windows_language", return_value=0x09), \
                mock.patch.object(words, "windows_region_language", return_value=words.KOREAN_LANGID):
            self.assertEqual(words.pick(), "ko")
            self.assertEqual(words.pick("en"), "en")

    def test_line_ending_follows_most_lines(self):
        mixed = os.path.join(self.tmp, "mixed.md")
        with open(mixed, "wb") as f:
            f.write(b"# Title\r\n\nline\nline\nline\n")
        self.assertEqual(words.line_ending(mixed), "\n")
        with open(mixed, "wb") as f:
            f.write(b"# Title\r\nline\r\nlast\n")
        self.assertEqual(words.line_ending(mixed), "\r\n")

    def test_korean_output_survives_an_old_code_page(self):
        # On Windows, output read by an AI tool goes through cp1252 or cp949 unless we say UTF-8.
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        r = subprocess.run([sys.executable, os.path.join(CHECKS, "practice.py"),
                            os.path.join(self.tmp, "try"), "--lang", "ko"],
                           capture_output=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        self.assertIn("연습", r.stdout.decode("utf-8"))

    # ---- paths ----

    def test_home_is_shown_as_tilde_with_forward_slashes(self):
        home = os.path.join(self.tmp, "Mina")
        with mock.patch.object(os.path, "expanduser", return_value=home):
            self.assertEqual(words.home(os.path.join(home, "projects", "app")), "~/projects/app")
            self.assertEqual(words.home(home), "~")
            self.assertEqual(words.home(home + "2"), home + "2")

    def test_same_folder_written_two_ways(self):
        self.assertTrue(scan.same_path(self.tmp, self.tmp.replace(os.sep, "/")))
        self.assertTrue(scan.inside(os.path.join(self.tmp, "a", "b"), self.tmp.replace(os.sep, "/")))
        self.assertFalse(scan.inside(self.tmp + "x", self.tmp))

    def test_git_top_folder_is_recognised(self):
        # git prints C:/Users/... on Windows; the copy is still the copy.
        git(self.tmp, "init", "-q", "--template=")
        os.makedirs(os.path.join(self.tmp, "inner"))
        self.assertTrue(scan.is_git_top(self.tmp))
        self.assertFalse(scan.is_git_top(os.path.join(self.tmp, "inner")))

    def test_a_half_made_copy_can_be_removed(self):
        # git's own files are read-only on Windows; a failed copy must still go away completely.
        copy = os.path.join(self.tmp, "copy")
        self.write("a.txt", "a\n", root=copy)
        git(copy, "init", "-q", "--template=")
        git(copy, "add", "-A")
        git(copy, "commit", "-q", "-m", "first")
        scan.remove_tree(copy)
        self.assertFalse(os.path.exists(copy))

    def test_files_outside_git_use_forward_slashes(self):
        self.write("src/deep/config.py", "x = 1\n")
        self.assertEqual(scan.list_files(self.tmp), ["src/deep/config.py"])

    def test_korean_file_names_from_git(self):
        self.write("메모/할일.txt", "hello\n")
        git(self.tmp, "init", "-q", "--template=")
        git(self.tmp, "-c", "core.quotepath=false", "add", "-A")
        self.assertEqual(scan.list_files(self.tmp), ["메모/할일.txt"])

    # ---- line endings ----

    def test_readme_keeps_windows_line_endings(self):
        copy = os.path.join(self.tmp, "app")
        self.write("README.md", "# Tiny App\r\n\r\nCounts things.\r\n\r\n## Use\r\n\r\nRun it.\r\n", root=copy)
        git(copy, "init", "-q", "--template=")
        git(copy, "add", "-A")
        git(copy, "commit", "-q", "-m", "first")
        gif = self.write("v/demo.gif", "GIF89a")
        code, out = quiet(show.main, "add", copy, "--video", gif, "--i-watched-it")
        self.assertEqual(code, 0, out)
        with open(os.path.join(copy, "README.md"), "rb") as f:
            data = f.read()
        self.assertIn(b"docs/demo/demo.gif", data)
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))  # every line still ends in \r\n

    def test_license_and_tape_are_written_with_plain_line_endings(self):
        code, out = quiet(lic.main, "write", self.tmp, "--pick", "mit", "--name", "Mina")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.tmp, "LICENSE"), "rb") as f:
            self.assertNotIn(b"\r\n", f.read())
        copy = os.path.join(self.tmp, "app")
        self.write("README.md", "# A\n\nB.\n\nRun `py app.py` to try it.\n", root=copy)
        code, out = quiet(show.main, "tape", copy)
        self.assertEqual(code, 0, out)
        with open(os.path.join(copy + "-show", "demo.tape"), "rb") as f:
            tape = f.read()
        self.assertNotIn(b"\r\n", tape)
        self.assertIn(b'Type "py app.py"', tape)

    # ---- libraries in a Windows virtual environment ----

    def test_windows_virtual_environment_libraries(self):
        self.write(".venv/Lib/site-packages/strict-1.0.dist-info/METADATA",
                   "Metadata-Version: 2.1\nName: strict\nLicense: GPL-3.0\n\n")
        self.write("pyproject.toml", '[project]\nname = "app"\n')
        names = [n for n, _ in lic.python_libraries(self.tmp)]
        self.assertEqual(names, ["strict"])

    # ---- clipboard ----

    def test_clip_exe_gets_utf16_without_a_mark(self):
        data = share.clipboard_bytes("안녕 ✓", "utf-16")
        self.assertFalse(data.startswith(codecs.BOM_UTF16_LE))
        self.assertEqual(data.decode("utf-16-le"), "안녕 ✓")

    def test_clipboard_falls_back_to_windows_clip(self):
        found = {"clip": r"C:\Windows\system32\clip.exe"}
        with mock.patch.object(share, "windows_clipboard", return_value=False), \
                mock.patch.object(share.shutil, "which", side_effect=found.get), \
                mock.patch.object(share.subprocess, "run") as run:
            self.assertTrue(share.copy_to_clipboard("안녕"))
        args, kwargs = run.call_args
        self.assertEqual(args[0], [found["clip"]])
        self.assertEqual(kwargs["input"], "안녕".encode("utf-16-le"))

    def test_no_clipboard_tool_says_so(self):
        with mock.patch.object(share, "windows_clipboard", return_value=False), \
                mock.patch.object(share.shutil, "which", return_value=None):
            self.assertFalse(share.copy_to_clipboard("x"))

    def test_windows_hands_text_over_without_clip(self):
        with mock.patch.object(share.sys, "platform", "win32"), \
                mock.patch.object(share, "windows_clipboard", return_value=True) as direct, \
                mock.patch.object(share.subprocess, "run") as run:
            self.assertTrue(share.copy_to_clipboard("안녕"))
        direct.assert_called_once_with("안녕")
        run.assert_not_called()

    @unittest.skipUnless(sys.platform == "win32", "needs a real Windows clipboard")
    def test_real_windows_clipboard_has_no_hidden_mark(self):
        text = "Receipt Buddy: 영수증 정리 ✓\nline two"
        if not share.windows_clipboard(text):
            self.skipTest("no clipboard on this machine")
        self.assertEqual(read_windows_clipboard(), text.replace("\n", "\r\n"))

    # ---- commands that would show private things, PowerShell and cmd ----

    def test_check_catches_windows_commands(self):
        lines = {
            "Get-Content .env": "shows-env-file",
            "type .env": "shows-env-file",
            "Get-ChildItem env:": "prints-settings",
            "gci env:": "prints-settings",
            "Get-ChildItem Env:": "prints-settings",
            "get-childitem -Path Env:": "prints-settings",
            "Write-Host $Env:OPENAI_API_KEY": "echoes-secret",
            "get-content .env": "shows-env-file",
            "GC .env": "shows-env-file",
            "Write-Host $env:OPENAI_API_KEY": "echoes-secret",
            "echo %GITHUB_TOKEN%": "echoes-secret",
            "dir $env:USERPROFILE\\.ssh": "ssh-folder",
            "type %USERPROFILE%\\.ssh\\id_ed25519": "ssh-folder",
        }
        for line, rule in lines.items():
            found = [f["rule"] for f in show.check_text("run.ps1", line + "\n")]
            self.assertIn(rule, found, line)
        for fine in ("py app.py", "dir", "echo hello", "Get-Content notes.txt"):
            self.assertEqual(show.check_text("run.ps1", fine + "\n"), [], fine)


if __name__ == "__main__":
    unittest.main()
