"""Tests for checks/practice.py: the practice project has the problems we promise."""
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import practice  # noqa: E402
import scan  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


class PracticeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.root = os.path.join(self.tmp, "unveil-practice")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def make(self):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return practice.main([self.root])

    def test_planted_problems_are_found(self):
        self.assertEqual(self.make(), 0)
        root = os.path.abspath(self.root)
        findings = scan.scan_files(root, scan.load_ignore(root))
        findings += scan.scan_history(root, scan.load_ignore(root), findings)
        rules = {f["rule"] for f in findings}
        for rule in ["openai-key", "risky-file", "private-ip", "home-path", "aws-access-key"]:
            self.assertIn(rule, rules)
        aws = [f for f in findings if f["rule"] == "aws-access-key"]
        self.assertTrue(all(f["where"] != "files" for f in aws), "AWS key should be in history only")

    def test_no_license_and_korean_readme(self):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            practice.main([self.root, "--lang", "ko"])
        self.assertFalse(os.path.exists(os.path.join(self.root, "LICENSE")))
        with open(os.path.join(self.root, "README.md"), encoding="utf-8") as f:
            self.assertIn("월별 요약", f.read())

    def test_refuses_a_folder_with_things_in_it(self):
        os.makedirs(self.root)
        open(os.path.join(self.root, "keep.txt"), "w").close()
        self.assertEqual(self.make(), 2)
        self.assertEqual(os.listdir(self.root), ["keep.txt"])


class PracticeArgsTest(unittest.TestCase):
    def test_help_makes_no_folder(self):
        tmp = tempfile.mkdtemp()
        cwd = os.getcwd()
        try:
            os.chdir(tmp)
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit):
                    practice.main(["--help"])
            self.assertEqual(os.listdir(tmp), [])
        finally:
            os.chdir(cwd)
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
