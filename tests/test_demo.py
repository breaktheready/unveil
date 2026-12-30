"""The one-command demo, and the promise that output shown in the docs is real."""
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import mock

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "checks"))
import demo  # noqa: E402
import practice  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"
ESC = re.compile(r"\033\[[0-9;]*m")


def read(rel):
    with open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def run(fn, *argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = fn(list(argv))
    return code, out.getvalue(), err.getvalue()


class DemoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        # The commands on screen, as someone who just cloned Unveil would see them.
        for patch in (mock.patch.object(tempfile, "tempdir", self.tmp),
                      mock.patch.object(words, "launcher", return_value="python3"),
                      mock.patch.object(words, "kit_script", side_effect=lambda name: "unveil/checks/" + name)):
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(scan.remove_tree, self.tmp)

    def test_before_has_findings_and_after_has_none(self):
        folder = os.path.join(self.tmp, "walk")
        os.makedirs(folder)
        before, after, info = demo.walk(folder, "en")
        self.assertEqual({f["rule"] for f in before},
                         {"openai-key", "aws-access-key", "risky-file", "private-ip", "home-path"})
        self.assertEqual(after, [])
        self.assertEqual((info["files"], info["left_behind"]), (4, [".env", "notes.md"]))

    def test_shows_no_key_and_leaves_nothing_behind(self):
        for lang in words.LANGS:
            code, out, err = run(demo.main, "--lang", lang)
            self.assertEqual((code, err), (0, ""))
            for secret in (practice.FAKE_OPENAI, practice.FAKE_AWS):
                self.assertNotIn(secret, out)
                self.assertNotIn(secret[8:20], out)
            self.assertNotIn(self.tmp, out)
        self.assertEqual(os.listdir(self.tmp), [])

    def test_colored_demo_says_exactly_what_the_plain_one_says(self):
        _, plain, _ = run(demo.main, "--lang", "en")
        with mock.patch.object(words, "COLOR", True):
            _, colored, _ = run(demo.main, "--lang", "en")
        self.assertNotEqual(plain, colored)
        self.assertEqual(ESC.sub("", colored), plain)

    def test_a_step_that_fails_is_told_plainly_and_cleaned_up(self):
        with mock.patch.object(demo.publish, "main", return_value=1):
            code, out, err = run(demo.main, "--lang", "en")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("The demo stopped partway", err)
        self.assertEqual(os.listdir(self.tmp), [])

    def shown(self, page, name):
        found = re.search(r"<!-- real output: %s -->\n+```text\n(.*?)```" % name, read(page), re.S)
        self.assertTrue(found, "%s has no block for %s" % (page, name))
        return found.group(1)

    def test_output_in_the_docs_is_what_the_scripts_print(self):
        self.maxDiff = None
        for lang, page in (("en", "docs/run-it-yourself.md"), ("ko", "docs/run-it-yourself.ko.md")):
            _, out, _ = run(demo.main, "--lang", lang)
            if lang == "en":  # the page's command has no --lang
                out = out.replace(" --lang en", "")
            self.assertEqual(self.shown(page, "demo"), out)
            project = os.path.join(self.tmp, "practice-" + lang)
            run(practice.main, project, "--lang", lang)
            _, out, _ = run(scan.main, project, "--lang", lang, "--no-gitleaks")
            self.assertEqual(self.shown(page, "scan"), out)

    def test_the_sentence_to_paste_is_the_same_everywhere(self):
        for lang, pages in (("en", ("README.md", "docs/windows.md", "docs/run-it-yourself.md")),
                            ("ko", ("README.ko.md", "docs/windows.ko.md", "docs/run-it-yourself.ko.md"))):
            for page in pages:
                self.assertIn(words.say(lang, "demo_prompt"), read(page), page)


class NextCommandTest(unittest.TestCase):
    def test_practice_ends_with_the_command_to_run_next(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _ = run(practice.main, os.path.join(tmp, "try it"))
            scan.remove_tree(os.path.join(tmp, "try it"))
        self.assertEqual(code, 0)
        last = out.splitlines()[-1]
        self.assertIn("scan.py", last)
        self.assertRegex(last, r"""['"].*try it['"]""")

    def test_practice_works_with_someones_own_git_settings(self):
        # Signed commits, and .env ignored everywhere: both common, both used to get in the way.
        with tempfile.TemporaryDirectory() as tmp:
            ignore = os.path.join(tmp, "ignore")
            with open(ignore, "w") as f:
                f.write(".env\n")
            config = os.path.join(tmp, "gitconfig")
            with open(config, "w") as f:
                f.write('[core]\n\texcludesFile = "%s"\n[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = no-such-gpg\n'
                        % ignore.replace(os.sep, "/"))
            root = os.path.join(tmp, "practice")
            with mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": config}):
                code, _, err = run(practice.main, root)
                self.assertEqual(code, 0, err)
                self.assertIn(".env", scan.git(root, "ls-files").stdout.split())
            scan.remove_tree(root)

    @unittest.skipIf(sys.platform == "win32", "Mac and Linux quoting")
    def test_paths_are_ready_to_paste(self):
        self.assertEqual(words.typed("~/my app"), "~/'my app'")
        self.assertEqual(words.typed("/srv/app"), "/srv/app")


if __name__ == "__main__":
    unittest.main()
