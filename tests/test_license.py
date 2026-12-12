"""Tests for checks/license.py: help picking a license."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import license as lic  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


def run(*argv):
    out = StringIO()
    with redirect_stdout(out), redirect_stderr(out):
        code = lic.main(list(argv))
    return code, out.getvalue()


class LicenseTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_look_without_a_license(self):
        code, out = run("look", self.root)
        self.assertEqual(code, 1)
        self.assertIn("no license yet", out)
        self.assertIn("not legal advice", out)

    def test_write_mit_with_name_and_year(self):
        code, out = run("write", self.root, "--pick", "mit", "--name", "Mina", "--year", "2026")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.root, "LICENSE"), encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(text.startswith("MIT License\n\nCopyright (c) 2026 Mina\n"))
        self.assertNotIn("[name]", text)
        code, out = run("look", self.root)
        self.assertEqual(code, 0)
        self.assertIn("MIT license", out)

    def test_mit_needs_a_name(self):
        code, out = run("write", self.root, "--pick", "mit")
        self.assertEqual(code, 2)
        self.assertFalse(os.path.exists(os.path.join(self.root, "LICENSE")))

    def test_full_texts_ship_with_the_kit(self):
        for pick, first in (("apache-2.0", "Apache License"), ("gpl-3.0", "GNU GENERAL PUBLIC LICENSE")):
            os.remove(os.path.join(self.root, "LICENSE")) if os.path.exists(os.path.join(self.root, "LICENSE")) else None
            code, out = run("write", self.root, "--pick", pick)
            self.assertEqual(code, 0, out)
            with open(os.path.join(self.root, "LICENSE"), encoding="utf-8") as f:
                text = f.read()
            self.assertIn(first, text[:300])
            self.assertGreater(len(text), 10000)

    def test_never_replaces_without_asking(self):
        self.write("LICENSE", "Some License\n")
        code, out = run("write", self.root, "--pick", "mit", "--name", "Mina")
        self.assertEqual(code, 2)
        with open(os.path.join(self.root, "LICENSE"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "Some License\n")
        code, out = run("write", self.root, "--pick", "mit", "--name", "Mina", "--replace")
        self.assertEqual(code, 0)

    def test_finds_gpl_libraries(self):
        self.write("node_modules/fine-lib/package.json", json.dumps({"name": "fine-lib", "license": "MIT"}))
        self.write("node_modules/@x/strict-lib/package.json", json.dumps({"name": "@x/strict-lib", "license": "GPL-3.0"}))
        self.write("node_modules/light-lib/package.json", json.dumps({"name": "light-lib", "license": "LGPL-2.1"}))
        self.write(".venv/lib/python3.12/site-packages/pyfine-1.0.dist-info/METADATA",
                   "Metadata-Version: 2.1\nName: pyfine\nLicense: BSD\n\nBody mentions GPL here.\n")
        self.write("package.json", json.dumps({"name": "app", "license": "MIT"}))
        code, out = run("look", self.root)
        self.assertEqual(code, 1)
        self.assertIn("@x/strict-lib (GPL-3.0)", out)
        self.assertIn("light-lib (LGPL-2.1)", out)
        self.assertNotIn("fine-lib (MIT)", out)
        self.assertNotIn("pyfine", out)  # the body after the headers doesn't count
        self.assertIn("package.json says: MIT", out)

    def test_korean_words(self):
        code, out = run("look", self.root, "--lang", "ko")
        self.assertIn("아직 라이선스가 없어요", out)


if __name__ == "__main__":
    unittest.main()
