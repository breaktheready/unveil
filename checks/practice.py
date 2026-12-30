#!/usr/bin/env python3
"""Make a small practice project to try Unveil on, with a few planted problems.

Beside the flow: something safe to try it on. (Map: checks/README.md)

    python3 practice.py ~/unveil-practice

Everything in it is made up. The "keys" are fake and can't unlock anything.
Writes only inside the folder you give, which must be new or empty.
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words  # noqa: E402

# Built from pieces so this file itself doesn't look like it holds keys.
FAKE_OPENAI = "sk-" + "proj-" + "PRACTICEonly" + "x7Q2" * 6
FAKE_AWS = "AKIA" + "PRACTICE" + "ONLY1234"
FAKE_IP = "192.168." + "0.12"
FAKE_HOME = "/Users" + "/mina/Documents/receipts/"

FILES_V1 = {
    "README.md": "# Receipt Buddy\n\nTurns a folder of receipts into a tidy monthly summary.\n\n"
                 "Drop receipts in `receipts/`, run `python3 src/app.py`, get `summary.md`.\n",
    "src/app.py": "from config import API_KEY\n\nRECEIPTS = [\n"
                  "    (\"Groceries\", 48.20), (\"Coffee\", 4.50), (\"Groceries\", 31.75),\n"
                  "    (\"Books\", 14.00), (\"Coffee\", 4.75), (\"Transit\", 22.00),\n]\n\n\n"
                  "def main():\n"
                  "    print('Summarizing %d receipts from December...' % len(RECEIPTS))\n"
                  "    totals = {}\n"
                  "    for kind, amount in RECEIPTS:\n"
                  "        totals[kind] = totals.get(kind, 0) + amount\n"
                  "    for kind, amount in sorted(totals.items(), key=lambda kv: -kv[1]):\n"
                  "        print('  %-10s $%6.2f' % (kind, amount))\n"
                  "    print('  %-10s $%6.2f' % ('Total', sum(totals.values())))\n\n\n"
                  "if __name__ == '__main__':\n    main()\n",
    "src/config.py": "# TODO: move this somewhere safer\nAPI_KEY = \"%s\"\n" % FAKE_OPENAI,
    ".env": "OPENAI_API_KEY=%s\n" % FAKE_OPENAI,
    "notes.md": "# My notes\n\n- Home server for testing: %s\n"
                "- Old receipts are in %s\n" % (FAKE_IP, FAKE_HOME),
    "aws.txt": "backup key %s\n" % FAKE_AWS,
}


# No LICENSE on purpose, so the practice run includes choosing one.
README_KO = ("# Receipt Buddy\n\n영수증 폴더를 깔끔한 월별 요약으로 바꿔 줘요.\n\n"
             "`receipts/`에 영수증을 넣고 `python3 src/app.py`를 실행하면 `summary.md`가 생겨요.\n")


def git(root, *args):
    env = dict(os.environ, GIT_AUTHOR_NAME="Practice", GIT_AUTHOR_EMAIL="practice@example.com",
               GIT_COMMITTER_NAME="Practice", GIT_COMMITTER_EMAIL="practice@example.com")
    # Someone's own git settings (signed commits, hooks) shouldn't stop a practice run.
    quiet = ["-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", *quiet, *args], cwd=root, check=True, capture_output=True, env=env)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make a small practice project with a few problems hidden on purpose.")
    ap.add_argument("folder", help="a new folder, for example unveil-practice")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    lang = words.pick(args.lang)
    root = os.path.abspath(os.path.expanduser(args.folder))
    if os.path.exists(root) and (not os.path.isdir(root) or os.listdir(root)):
        print(words.say(lang, "stop_not_empty", words.home(root)), file=sys.stderr)
        return 2
    os.makedirs(root, exist_ok=True)
    files = dict(FILES_V1, **({"README.md": README_KO} if lang == "ko" else {}))
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    git(root, "init", "-q", "--template=")
    git(root, "symbolic-ref", "HEAD", "refs/heads/main")
    # --force: many people have git ignore .env everywhere, and here it's one of the planted problems.
    git(root, "add", "-A", "--force")
    git(root, "commit", "-q", "-m", "First version")
    os.remove(os.path.join(root, "aws.txt"))
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Remove backup key")
    print(words.paint(words.say(lang, "practice_ready", words.home(root)), "bold", "green"))
    print(words.say(lang, "practice_what"))
    print(words.say(lang, "practice_fake"))
    print("")
    asked = ["--lang", lang] if args.lang else []
    print(words.say(lang, "practice_next", words.run_line("scan.py", words.home(root), *asked)))
    return 0


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
