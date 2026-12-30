"""Every rule in checks/rules.py is tried here, so a new one needs no test of its own."""
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import publish  # noqa: E402
import rules  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402


def found(value):
    # A plain call with no "key =" beside it, the way AI tools often write it.
    return scan.scan_text("connect(%s)" % value, "app.js", "files", [])


class RulesTest(unittest.TestCase):
    def test_each_rule_finds_its_made_up_values_and_no_other_rule_does(self):
        for rule in rules.RULES:
            self.assertTrue(rule.finds, "%s needs a made-up value in finds" % rule.id)
            for value in rule.finds:
                with self.subTest(rule=rule.id):
                    self.assertEqual([f["rule"] for f in found(value)], [rule.id])

    def test_look_alikes_stay_quiet(self):
        for rule in rules.RULES:
            for value in rule.skips:
                with self.subTest(rule=rule.id, value=value):
                    self.assertEqual(found(value), [])

    def test_a_secret_is_hidden_and_the_rest_is_shown(self):
        for rule in rules.RULES:
            for value in rule.finds:
                with self.subTest(rule=rule.id):
                    m = re.search(rule.pattern, value)
                    if not m:
                        continue  # the first test already says so, in plainer words
                    secret = m.group(1) if m.groups() else m.group(0)
                    shown = json.dumps(found(value), ensure_ascii=False)
                    (self.assertNotIn if rule.secret else self.assertIn)(json.dumps(secret)[1:-1], shown)

    def test_ids_are_unique_and_plain(self):
        ids = [r.id for r in rules.RULES]
        self.assertEqual(len(ids), len(set(ids)))
        for i in ids:
            self.assertRegex(i, r"^[a-z0-9]+(-[a-z0-9]+)*$")  # people type these in .unveilignore

    def test_a_rule_hides_its_value_unless_it_says_otherwise(self):
        self.assertTrue(rules.Rule("acme-key", "Acme API key", "Acme API 키", "x", ["x"]).secret)
        # What people have to see to judge. Adding to this list deserves a second thought.
        self.assertEqual({r.id for r in rules.RULES if not r.secret},
                         {"private-ip", "home-path", "email", "phone-number"})

    def test_names_come_in_both_languages(self):
        for en, ko in [(r.en, r.ko) for r in rules.RULES] + [(en, ko) for _, en, ko in rules.RISKY_FILES]:
            self.assertTrue(en and ko)
            self.assertEqual(words.what("ko", en), ko)

    def test_private_files_never_reach_the_clean_copy(self):
        for pattern, _, _ in rules.RISKY_FILES:
            name = pattern.replace("*", "x")
            self.assertTrue(any(scan.matches(name, p) for p, _ in publish.DEFAULT_DENY), name)

    def test_the_example_people_copy_really_works(self):
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        with open(os.path.join(root, "CONTRIBUTING.md"), encoding="utf-8") as f:
            shown = re.findall(r"^ *```python\r?\n(.*?)^ *```", f.read(), re.S | re.M)
        examples = [s for s in shown if "Rule(" in s]
        self.assertEqual(len(examples), 2, "one in English, one in Korean")
        for text in examples + [rules.__doc__[rules.__doc__.index("    Rule("):rules.__doc__.index("In order:")]]:
            rule = eval("[%s]" % text.strip(), {"Rule": rules.Rule})[0]
            for value in rule.finds:
                self.assertEqual(re.search(rule.pattern, value).group(1), value)
            for value in rule.skips:
                self.assertIsNone(re.search(rule.pattern, value))


if __name__ == "__main__":
    unittest.main()
