"""Plant fake secrets in a throwaway repo and make sure the scanner catches them.

Fake values are built at runtime so this file itself doesn't look like a leak
to GitHub push protection or other scanners.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import scan  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"

FAKE_GH = "ghp" + "_" + "A1b2C3d4" * 5          # 40 chars after prefix
FAKE_AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
FAKE_ANT = "sk-ant-" + "api03-" + "x" * 30
FAKE_TG = "123456789" + ":" + "AAH" + "b" * 32
FAKE_STRIPE_TEST = "sk" + "_test_" + "51Hq" + "Z9y" * 8
FAKE_BY_RULE = {
    "google-api-key": ["AIza" + "Sy" + "k9Q" * 11, "AQ" + "." + "Ab8RN6" + "k9Q_" * 11],
    "openrouter-key": ["sk-" + "or-v1-" + "ab12" * 16],
    "ai-service-key": ["sk-" + "ab12" * 8],
    "openai-key": ["sk-" + "proj-" + "aB3_" * 12, "sk-" + "aB3d" * 12],
    "anthropic-key": [FAKE_ANT],
    "supabase-key": ["sb_" + "secret_" + "aB3d" * 5 + "Zz" + "_" + "1f2e3d4c", "sbp" + "_" + "ab12" * 10],
    "huggingface-token": ["hf" + "_" + "aBcD" * 8 + "Ef"],
    "groq-key": ["gsk" + "_" + "aB3d" * 13],
    "xai-key": ["xai" + "-" + "aB3d" * 20],
    "npm-token": ["npm" + "_" + "aB3d" * 9],
    "gitlab-token": ["glpat" + "-" + "aB3d" * 5],
    "sendgrid-key": ["SG" + "." + "aB3d" * 5 + "Zz" + "." + "aB3d" * 10 + "Xyz"],
    "webhook-url": ["https://discord" + ".com/api/webhooks/" + "123456789012345678/" + "aB3d" * 17,
                    "https://hooks.slack" + ".com/services/" + "T0AB12CD3/B0AB12CD3/" + "aB3d" * 6],
}


def sh(cwd, *cmd):
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)


def run(path, *extra):
    buf = StringIO()
    with redirect_stdout(buf):
        code = scan.main([path, "--json", "--no-gitleaks"] + list(extra))
    return code, json.loads(buf.getvalue())["findings"]


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        sh(self.root, "git", "init", "-q")
        sh(self.root, "git", "config", "user.email", "t@example.com")
        sh(self.root, "git", "config", "user.name", "t")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text, mode="w"):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, mode) as f:
            f.write(text)

    def commit(self, msg="c"):
        sh(self.root, "git", "add", "-A")
        sh(self.root, "git", "commit", "-q", "-m", msg)

    def rules(self, findings):
        return {f["rule"] for f in findings}

    def test_folder_without_git_doesnt_mention_past_versions(self):
        with tempfile.TemporaryDirectory() as plain:
            with open(os.path.join(plain, "a.txt"), "w") as f:
                f.write("hello\n")
            buf = StringIO()
            with redirect_stdout(buf):
                code = scan.main([plain, "--no-gitleaks"])
            self.assertEqual(code, 0)
            self.assertNotIn("past versions", buf.getvalue())
            self.assertIn("All clear", buf.getvalue())

    def test_kit_folder_is_skipped(self):
        # Unveil downloaded into the project as .unveil/ (its own git repo) is never scanned.
        kit = os.path.join(self.root, ".unveil")
        os.makedirs(kit)
        sh(kit, "git", "init", "-q")
        self.write(".unveil/tests/fixture.py", "HOST = '10.0.0." + "5'\n")
        self.write("main.py", "print('hello')\n")
        sh(self.root, "git", "add", "main.py")
        sh(self.root, "git", "commit", "-q", "-m", "c")
        code, findings = run(self.root)
        self.assertEqual((code, findings), (0, []))

    def test_clean_repo_passes(self):
        self.write("main.py", "print('hello')\n")
        self.commit()
        code, findings = run(self.root)
        self.assertEqual(code, 0, findings)

    def test_catches_planted_values(self):
        self.write("config.py", "\n".join([
            "GH = '%s'" % FAKE_GH,
            "AWS = '%s'" % FAKE_AWS,
            "ANT = '%s'" % FAKE_ANT,
            "BOT = '%s'" % FAKE_TG,
            "api_key = 'hunter2hunter2'",
            "HOST = '192.168.0.12'",
            "TS = '100.101.102.103'",
            "LOG = '/Users/alice/projects/app/log.txt'",
            "OWNER = 'someone@acme-corp.io'",
        ]))
        self.write(".env", "X=1\n")
        self.commit()
        code, findings = run(self.root)
        self.assertEqual(code, 1)
        got = self.rules(findings)
        for rule in ["github-token", "aws-access-key", "anthropic-key", "telegram-bot-token",
                     "assigned-secret", "private-ip", "home-path", "email", "risky-file"]:
            self.assertIn(rule, got)

    def test_each_ai_service_key_gets_its_own_name(self):
        # A plain call with no "key =" beside it, the way AI tools often write it.
        # One rule each, so nobody is sent to the wrong site to turn a key off.
        for rule, values in FAKE_BY_RULE.items():
            for value in values:
                got = scan.scan_text('connect("%s")' % value, "app.js", "files", [])
                self.assertEqual([f["rule"] for f in got], [rule], rule)
                self.assertIn(rule, scan.MASKED_RULES)
                self.assertNotIn(value, json.dumps(got))

    def test_a_webhook_address_hides_the_part_that_works_like_a_key(self):
        for value in FAKE_BY_RULE["webhook-url"]:
            shown = scan.scan_text(value, "bot.py", "files", [])[0]["match"]
            self.assertNotIn(value[-24:], shown)
            self.assertIn("chars)", shown)

    def test_public_and_look_alike_values_stay_quiet(self):
        # Supabase's publishable key is made to be public; the rest only look similar.
        for text in ["sb_" + "publishable_" + "aB3d" * 7, "hf_hub_download", "FAQ." + "x" * 60,
                     "npm_config_registry", "glpat-short", "https://hooks.slack.com/services/",
                     "https://discord.com/api/webhooks/", "xai-sdk-python", "gsk_short", "ask-me-anything-about-this-little-project"]:
            self.assertEqual(scan.scan_text('x("%s")' % text, "app.js", "files", []), [], text)

    def test_secret_values_are_masked(self):
        self.write("a.py", "T = '%s'\n" % FAKE_GH)
        self.commit()
        _, findings = run(self.root)
        out = json.dumps(findings)
        self.assertNotIn(FAKE_GH, out)

    def test_finds_secret_deleted_in_later_commit(self):
        self.write("a.py", "T = '%s'\n" % FAKE_GH)
        self.commit("add")
        self.write("a.py", "T = None\n")
        self.commit("remove")
        code, findings = run(self.root)
        # Only in history: the clean copy leaves it behind, so nothing is needed from the person.
        self.assertEqual(code, 0)
        old = [f for f in findings if f["where"].startswith("history")]
        self.assertTrue(old and all(f["stays_behind"] for f in old))
        code, _ = run(self.root, "--no-history")
        self.assertEqual(code, 0)

    def test_stripe_test_key_and_phone_numbers(self):
        self.write("src/pay.js", "const stripe = Stripe('%s');\n" % FAKE_STRIPE_TEST)
        self.write("data/customers.csv", "name,phone\nMina Park," + "010-" + "4821-" + "7730\n"
                   + "Sam Lee,+1 " + "415-" + "867-" + "5309\n")
        self.commit()
        code, findings = run(self.root)
        self.assertEqual(code, 1)
        got = self.rules(findings)
        self.assertIn("stripe-test-key", got)
        phones = [f["match"] for f in findings if f["rule"] == "phone-number"]
        self.assertEqual(len(phones), 2, phones)
        self.assertNotIn(FAKE_STRIPE_TEST, json.dumps(findings))

    def test_phone_lookalikes_are_not_flagged(self):
        self.write("a.py", "\n".join([
            "VERSION = '1.2.3'", "DAY = '2026-12-12'", "HOST = 'example.com'",
            "ID = 20261212123456", "DEMO = '(415) 555-0134'", "KO = '010-0000-0000'",
        ]) + "\n")
        self.commit()
        code, findings = run(self.root)
        self.assertNotIn("phone-number", self.rules(findings), findings)

    def test_placeholders_are_not_flagged(self):
        self.write("README.md", "Mail noreply@example.com, see /Users/you/project\n")
        self.write(".env.example", "API_KEY=\n")
        self.commit()
        code, findings = run(self.root)
        self.assertEqual(code, 0, findings)

    def test_photo_gps(self):
        jpeg = b"\xff\xd8\xff\xe1\x00\x20Exif\x00\x00MM\x00\x2a" + b"\x88\x25" + b"\x00" * 20
        self.write("pic.jpg", jpeg, mode="wb")
        self.commit()
        _, findings = run(self.root)
        self.assertIn("photo-gps", self.rules(findings))

    def test_unveilignore(self):
        self.write("docs/net.md", "Example LAN: 192.168.1.1\n")
        self.write(".unveilignore", "private-ip:docs/*\n")
        self.commit()
        code, findings = run(self.root, "--no-history")
        self.assertEqual(code, 0, findings)

    def test_lists_written_on_windows(self):
        # Windows PowerShell 5.1 writes `echo notes.md > leave-out.txt` as UTF-16;
        # Notepad can add a UTF-8 BOM. Both should read like plain text.
        self.write("utf16.txt", "notes.md\r\n# a comment\r\n".encode("utf-16"), mode="wb")
        self.write("bom.txt", "\ufeffnotes.md\n".encode("utf-8"), mode="wb")
        self.assertEqual(scan.read_patterns(os.path.join(self.root, "utf16.txt")), ["notes.md"])
        self.assertEqual(scan.read_patterns(os.path.join(self.root, "bom.txt")), ["notes.md"])

    def test_unveilignore_in_utf16(self):
        self.write("docs/net.md", "Example LAN: 192.168.1.1\n")
        self.write(".unveilignore", "private-ip:docs/*\r\n".encode("utf-16"), mode="wb")
        self.commit()
        code, findings = run(self.root, "--no-history")
        self.assertEqual(code, 0, findings)

    def text(self, *extra):
        buf = StringIO()
        with redirect_stdout(buf):
            code = scan.main([self.root, "--no-gitleaks"] + list(extra))
        return code, buf.getvalue()

    def test_all_clear_when_only_things_left_behind(self):
        self.write(".env", "OPENAI_API_KEY=%s\n" % ("sk-" + "proj-" + "x" * 30))
        self.write("notes.md", "Home server 192.168.0.12\n")
        self.write("deny.txt", "notes.md\n")
        self.commit()
        code, out = self.text("--deny", os.path.join(self.root, "deny.txt"))
        self.assertEqual(code, 0, out)
        self.assertTrue(out.startswith("All clear."), out)
        self.assertIn("Staying behind on their own", out)
        self.assertIn("turn it off on the site that made it", out)

    def test_count_says_how_many_stay_behind(self):
        self.write(".env", "OPENAI_API_KEY=%s\n" % ("sk-" + "proj-" + "x" * 30))
        self.write("notes.md", "Home server 192.168.0.12\n")
        self.commit()
        code, out = self.text()
        first = out.splitlines()[0]
        self.assertIn("stay behind on their own", first)

    def test_summary_and_next_steps(self):
        self.write("a.py", "T = '%s'\n" % FAKE_GH)
        self.write("notes.md", "Home server 192.168.0.12\n")
        self.commit()
        code, out = self.text()
        self.assertEqual(code, 1)
        self.assertIn(" !   1  to fix before sharing", out)
        self.assertIn(" ?   1  worth a quick look", out)
        self.assertIn("Take the key or password out of a.py:1.", out)
        self.assertIn("private-ip:notes.md", out)
        # Nothing stays behind here, but a key that was ever online still has to be turned off.
        self.assertIn("turn it off on the site that made it", out)
        self.assertNotIn(FAKE_GH, out)

    def test_the_line_it_suggests_for_unveilignore_works(self):
        self.write("notes.md", "Home server 192.168.0.12\n")
        self.commit()
        self.assertIn("private-ip:notes.md", self.text()[1])
        self.write(".unveilignore", "private-ip:notes.md\n")
        code, out = self.text()
        self.assertEqual(code, 0, out)
        self.assertIn("where.py", out)

    def test_no_folder_or_missing_list_gets_plain_words(self):
        for argv, want in (([], "Which folder should I look at?"),
                           ([self.root, "--deny", os.path.join(self.root, "nope.txt")], "leave-out list")):
            err = StringIO()
            with redirect_stderr(err):
                self.assertEqual(scan.main(argv), 2)
            self.assertIn(want, err.getvalue())

    def test_old_keys_are_found_with_diff_noprefix_set(self):
        sh(self.root, "git", "config", "diff.noprefix", "true")
        self.write("a.py", "T = '%s'\n" % FAKE_GH)
        self.commit("add")
        self.write("a.py", "T = None\n")
        self.commit("remove")
        _, findings = run(self.root)
        self.assertIn("github-token", self.rules(findings))

    def test_files_too_big_to_open_are_named(self):
        self.write("clip.mp4", "\0" * (scan.MAX_FILE_BYTES + 1))
        self.write("just-fits.txt", "\0" * scan.MAX_FILE_BYTES)
        self.commit()
        code, out = self.text()
        self.assertEqual(code, 0)
        self.assertIn("All clear", out)
        self.assertIn("all but the big ones named below", out.splitlines()[0])
        self.assertIn("\n  clip.mp4\n", out)
        self.assertNotIn("just-fits.txt", out)
        self.assertIn("너무 커서", self.text("--lang", "ko")[1])
        buf = StringIO()
        with redirect_stdout(buf):
            scan.main([self.root, "--json", "--no-gitleaks"])
        self.assertEqual(json.loads(buf.getvalue())["skipped"], ["clip.mp4"])
        # The line it suggests settles it.
        self.assertIn("big-file:clip.mp4", out)
        self.write(".unveilignore", "big-file:clip.mp4\n")
        self.assertNotIn("clip.mp4", self.text()[1])

    def test_big_files_that_stay_home_are_not_named(self):
        self.write("data.sqlite", "\0" * (scan.MAX_FILE_BYTES + 1))
        self.write("movie.mov", "\0" * (scan.MAX_FILE_BYTES + 1))
        self.commit()
        with tempfile.TemporaryDirectory() as tmp:
            deny = os.path.join(tmp, "leave-out.txt")
            with open(deny, "w") as f:
                f.write("movie.mov\n")
            _, out = self.text("--deny", deny)
        self.assertNotIn("Too big", out)
        self.assertNotIn("big ones", out)

    def test_a_long_list_of_big_files_is_cut_with_a_count(self):
        names = ["f%02d.bin" % n for n in range(scan.SHOWN_SKIPPED + 3)]
        out = scan.report([], skipped=names)
        self.assertIn(names[scan.SHOWN_SKIPPED - 1], out)
        self.assertNotIn(names[scan.SHOWN_SKIPPED], out)
        self.assertIn("and 3 more", out)

    def test_an_old_key_in_a_file_too_big_to_open_is_not_waved_through(self):
        # History shows the key, but nobody opened today's file. It could still be in there.
        with mock.patch.object(scan, "MAX_FILE_BYTES", 200):
            self.write("data.json", "x\n" * 200 + "T = '%s'\n" % FAKE_GH)
            self.commit()
            code, out = self.text()
        self.assertEqual(code, 1)
        self.assertNotIn("All clear.", out)
        self.assertNotIn("only in an old version", out)
        self.assertIn("today's file is too big for me to open", out)
        self.assertNotIn(FAKE_GH, out)

    def test_korean_report(self):
        self.write("a.py", "T = '%s'\n" % FAKE_GH)
        self.commit()
        code, out = self.text("--lang", "ko")
        self.assertEqual(code, 1)
        self.assertIn("이것부터 함께 정리해요", out)
        self.assertIn("GitHub 토큰", out)
        self.assertIn("[github-token]", out)
        self.assertNotIn(FAKE_GH, out)


if __name__ == "__main__":
    unittest.main()
