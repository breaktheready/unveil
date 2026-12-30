#!/usr/bin/env python3
"""See what Unveil does, in one command, without touching any of your files.

Beside the flow: runs find, clean up and check again on the practice project. (Map: checks/README.md)

    python3 checks/demo.py [--lang ko]

Makes the practice project (fake keys only) in a temporary folder, checks it,
fixes it, makes the clean copy, checks that too, and shows before and after on
one screen. The checks are the real ones, not a recording. The temporary
folder is removed at the end. No network calls.

Exit codes: 0 = the clean copy came out clean, 1 = it didn't, 2 = it couldn't run.
"""
import argparse
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card  # noqa: E402
import license as lic  # noqa: E402
import practice  # noqa: E402
import publish  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402

KEY_FILE = "src/config.py"
NOTES = "notes.md"
FIXED = 'import os\n\nAPI_KEY = os.environ.get("OPENAI_API_KEY", "")\n'


def quietly(step, argv):
    """Run one of the other scripts without its own output. Stops if it didn't work."""
    out = StringIO()
    with redirect_stdout(out), redirect_stderr(out):
        code = step(argv)
    if code:
        raise RuntimeError(out.getvalue().strip())


def look(root):
    """Everything in a project and its old versions, keys in files first."""
    found = scan.scan_files(root, [])
    found += scan.scan_history(root, [], found)
    return sorted(scan.distinct(found), key=lambda f: (not scan.is_urgent(f), f["rule"] == "risky-file"))


def walk(folder, lang):
    """The whole journey in FOLDER: findings before, findings after, and the card."""
    project, copy = os.path.join(folder, "unveil-practice"), os.path.join(folder, "receipt-buddy")
    leave_out = os.path.join(folder, "leave-out.txt")
    quietly(practice.main, [project, "--lang", lang])
    before = look(project)

    with open(os.path.join(project, *KEY_FILE.split("/")), "w", encoding="utf-8", newline="\n") as f:
        f.write(FIXED)
    with open(leave_out, "w", encoding="utf-8", newline="\n") as f:
        f.write(NOTES + "\n")
    quietly(lic.main, ["write", project, "--pick", "mit", "--name", "Mina", "--lang", lang])
    practice.git(project, "add", "LICENSE")
    quietly(publish.main, [project, copy, "--deny", leave_out, "--author-name", "Mina",
                           "--author-email", "mina@example.com", "--lang", lang])
    return before, look(copy), card.build(copy, copy + ".PUBLISH_MANIFEST.txt")


def render(before, after, info, lang="en", asked=()):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    paint = words.paint

    def scene(key, line, *tone):
        return [words.badge(say(key), *tone) + " " + paint(line, "bold"), ""]

    def finding(f):
        mark = scan.URGENT_MARK if scan.is_urgent(f) else scan.CHECK_MARK
        return "  %s %s" % (paint(mark[0], "bold", *mark[1:]), scan.row(f, lang))

    lines = [paint(say("demo_head"), "bold"), say("demo_intro"), ""]
    lines += scene("demo_before", say("demo_before_line", len(before)), "red")
    lines += [finding(f) for f in before] + [""]
    lines += scene("demo_fix", say("demo_fix_line"))
    for text in (say("demo_fix_key", KEY_FILE), say("demo_fix_notes", NOTES), say("demo_fix_license"),
                 say("demo_fix_copy")):
        lines.append("  %s %s" % (paint("✓", "bold", "green"), text))
    lines.append("")
    lines += scene("demo_after", say("demo_after_line", len(after)), "red" if after else "green")
    if after:
        lines += [finding(f) for f in after] + [""]
    lines += [card.render(info, lang)]  # ends with its own line break, so a blank line follows
    lines += [paint(say("demo_yours"), "bold"), "", "  " + say("demo_yours_ai"), "  " + paint(say("demo_prompt"), "bold"),
              "", "  " + say("demo_yours_self"),
              "  " + paint(words.run_line("scan.py", say("demo_folder"), *asked), "bold")]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="See what Unveil does, on a made-up project with fake keys.")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    lang = words.pick(args.lang)
    folder = tempfile.mkdtemp(prefix="unveil-demo-")
    try:
        before, after, info = walk(folder, lang)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as e:
        print(words.say(lang, "demo_broke", e), file=sys.stderr)
        return 2
    finally:
        scan.remove_tree(folder)
    print(render(before, after, info, lang, ["--lang", lang] if args.lang else []), end="")
    return 1 if after else 0


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
