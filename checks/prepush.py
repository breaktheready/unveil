#!/usr/bin/env python3
"""Check what a push would send, right before git sends it.

In the flow: check again, on every later push. (Map: checks/README.md)

    python3 checks/prepush.py install PROJECT [--keep-mine] [--lang ko]
    python3 checks/prepush.py remove PROJECT

install adds a small git "pre-push" hook to the project. From then on, git runs
this script before every push. If something needs a look, the push stops and
nothing goes online. remove takes the hook out again.

scan.py forgives things only in old versions and files like .env, because the
clean copy leaves them behind. A push doesn't, so this looks at every file in
every commit the push would send, as git stored it.

It makes no network calls and never pushes by itself.

Exit codes: 0 = fine, 1 = the push was held back, 2 = usage or runtime error
(git holds the push back then, too).
"""
import argparse
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan  # noqa: E402
import words  # noqa: E402

START = "# Unveil's check before each push. Take it out with: prepush.py remove"
END = "# End of Unveil's check."
MINE = "pre-push.before-unveil"  # where a hook that was already there waits, unchanged

HOOK = """#!/bin/sh
%(start)s
refs=$(cat)
here=$(dirname "$0")
kit=%(kit)s
found=
if [ -f "$kit" ]; then
  for python in %(python)s python3 py python; do
    if "$python" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; then
      found=yes
      break
    fi
  done
fi
if [ -z "$found" ]; then
  printf '%%s\\n' %(lost)s >&2
  exit 1
fi
printf '%%s\\n' "$refs" | "$python" "$kit" %(lang)srun "$@" || exit 1
if [ -x "$here/%(mine)s" ]; then
  if [ -n "$refs" ]; then
    printf '%%s\\n' "$refs" | "$here/%(mine)s" "$@" || exit 1
  else
    "$here/%(mine)s" "$@" </dev/null || exit 1
  fi
fi
exit 0
%(end)s
"""


class GitError(Exception):
    pass


def git_bytes(root, args, given=None):
    r = subprocess.run(["git", "-C", root] + args, input=given, capture_output=True, check=False)
    if r.returncode != 0:
        raise GitError(r.stderr.decode("utf-8", "replace").strip() or "git " + args[0])
    return r.stdout


# ---------------------------------------------------------------- what a push would send

def is_zero(sha):
    return not sha.strip("0")


def outgoing_commits(root, lines, remote):
    """(new commits, newest first; the versions being pushed; what is online already)."""
    tips, known = [], []
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        _, local, _, there = parts
        if is_zero(local):
            continue  # deleting a branch sends nothing
        tips.append(local)
        if not is_zero(there) and scan.git(root, "cat-file", "-e", there).returncode == 0:
            known.append(there)
    if not tips:
        return [], [], []
    not_these = known
    if remote in scan.git(root, "remote").stdout.splitlines():
        not_these = known + ["--remotes=" + remote]
    out = git_bytes(root, ["rev-list"] + tips + ["--not"] + not_these)
    return out.decode("ascii").split(), tips, not_these


def outgoing_files(root, commits, tips):
    """(commit, path, blob, is it in the newest version) for each file version the push adds."""
    out = git_bytes(root, ["diff-tree", "--stdin", "-r", "-m", "--root", "--no-renames", "--raw", "-z", "--no-abbrev"],
                    "".join(c + "\n" for c in commits).encode("ascii"))
    now = set()
    for tip in tips:
        for entry in git_bytes(root, ["ls-tree", "-r", "-z", tip]).split(b"\0"):
            if entry:
                info, _, path = entry.partition(b"\t")
                now.add((path, info.split()[2]))
    seen, files, commit = set(), [], ""
    tokens = iter(out.split(b"\0"))
    for token in tokens:
        token = token.strip()
        if not token.startswith(b":"):
            commit = token.decode("ascii") or commit
            continue
        path = next(tokens)
        _, mode, _, blob, _ = token.split()
        if is_zero(blob.decode("ascii")) or mode == b"160000" or (path, blob) in seen:
            continue  # deleted, a submodule, or already on the list
        seen.add((path, blob))
        files.append((commit, path.decode("utf-8", "replace"), blob.decode("ascii"), (path, blob) in now))
    # What's in the newest version first: it has a line number a person can go to.
    return sorted(files, key=lambda f: not f[3])


def sent_objects(root, tips, online):
    """Everything git would really send. Merging in work that's online already adds nothing new."""
    out = git_bytes(root, ["rev-list", "--objects"] + tips + ["--not"] + online)
    return {line.split(b" ")[0].decode("ascii") for line in out.splitlines()}


def check(root, lines, remote):
    """(findings, files too big to open, number of commits) for one push."""
    commits, tips, online = outgoing_commits(root, lines, remote)
    if not commits:
        return [], [], 0
    sent = sent_objects(root, tips, online)
    files = [f for f in outgoing_files(root, commits, tips)
             if f[2] in sent and not scan.is_kit_path(f[1]) and f[1] != ".unveilignore"]
    blobs = list(dict.fromkeys(f[2] for f in files))
    sizes = {}
    asked = git_bytes(root, ["cat-file", "--batch-check=%(objectname) %(objectsize)"],
                      "".join(b + "\n" for b in blobs).encode("ascii"))
    for line in asked.decode("ascii").splitlines():
        blob, size = line.split()
        if not size.isdigit():
            raise GitError("git couldn't open " + blob)
        sizes[blob] = int(size)

    ignore = scan.load_ignore(root)
    findings, skipped, seen = [], [], set()
    reader = subprocess.Popen(["git", "-C", root, "cat-file", "--batch"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        for commit, path, blob, is_now in files:
            where = "files" if is_now else "history (commit %s)" % commit[:10]
            found = scan.scan_name(path, ignore, where)
            if sizes[blob] > scan.MAX_FILE_BYTES:
                if not found and path not in skipped and not scan.ignored(ignore, "big-file", path):
                    skipped.append(path)
            else:
                reader.stdin.write(blob.encode("ascii") + b"\n")
                reader.stdin.flush()
                reader.stdout.readline()
                data = reader.stdout.read(sizes[blob])
                reader.stdout.read(1)
                if len(data) != sizes[blob]:
                    raise GitError("git couldn't open " + path)
                found += scan.scan_data(data, path, ignore, where)
            # The same value in an older version of the same file is one problem, not two.
            fresh = [f for f in found if (f["rule"], path, f["match"]) not in seen]
            seen.update((f["rule"], path, f["match"]) for f in fresh)
            if not is_now:
                for f in fresh:
                    f["line"] = None  # a line number in an old version leads nowhere
            findings += fresh
    finally:
        reader.stdin.close()
        reader.stdout.close()
        reader.wait()
    return findings, skipped, len(commits)


def report(findings, skipped, commits, lang):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    found = scan.distinct(findings)
    urgent = [f for f in found if scan.is_urgent(f)]
    look = [f for f in found if not scan.is_urgent(f)]
    lines = ["", words.paint(say("hook_held_one") if len(found) == 1 else say("hook_held_many", len(found)), "bold"), ""]
    for items, mark, key in ((urgent, scan.URGENT_MARK, "urgent"), (look, scan.CHECK_MARK, "check")):
        if items:
            lines.append(words.badge(*mark) + " " + words.paint(say(key), "bold"))
            lines += ["  %s  %s" % (scan.row(f, lang), words.paint("[%s]" % f["rule"], "dim")) for f in items]
            lines.append("")
    lines += scan.skipped_note(skipped, lang)

    def places(items):
        names = list(dict.fromkeys(items))
        return ", ".join(names[:3]) + (" …" if len(names) > 3 else "")

    private = [f["path"] for f in urgent if f["rule"] == "risky-file"]
    # Something only in an old version isn't in today's file to take out. The step about commits covers it.
    keys = [scan.place(f) for f in urgent if f["path"] not in private and f["where"] == "files"]
    steps = []
    if keys:
        steps.append(say("next_fix", places(keys)))
    if private:
        steps.append(say("hook_file", places(private), words.typed(private[0])))
    if urgent:
        steps.append(say("hook_was_online"))
    if look:
        steps.append(say("hook_look", "%s:%s" % (look[0]["rule"], look[0]["path"])))
    # A fix in a new commit doesn't help while the older one still goes along.
    steps.append(say("hook_amend" if commits == 1 else "hook_older"))
    steps.append(say("hook_again"))
    lines.append(words.paint(say("next_head"), "bold"))
    lines += ["  %d. %s" % (n, s) for n, s in enumerate(steps, 1)]
    lines += ["", say("next_ai"), "", words.paint(say("hook_nothing_sent"), "green"), ""]
    return "\n".join(lines)


def run(rest, lang):
    root = scan.git(".", "rev-parse", "--show-toplevel").stdout.strip() or os.getcwd()
    # Bytes, because branch names are UTF-8 even where Windows would read them in its old code page.
    lines = sys.stdin.buffer.read().decode("utf-8", "replace").splitlines()
    try:
        findings, skipped, commits = check(root, lines, rest[0] if rest else "")
    except (GitError, OSError) as e:
        print(words.say(lang, "hook_broke", e), file=sys.stderr)
        return 2
    if findings:
        print(report(findings, skipped, commits, lang))
        return 1
    if commits:
        for line in scan.skipped_note(skipped, lang):
            print(line)
        print(words.say(lang, "hook_ok_but_big" if skipped else "hook_ok"))
    return 0


# ---------------------------------------------------------------- putting the hook in, taking it out

def hook_file(root):
    common = scan.git(root, "rev-parse", "--git-common-dir").stdout.strip()
    return os.path.join(root, common, "hooks", "pre-push")


def hooks_elsewhere(root):
    """The folder git was told to look for hooks in, if it isn't the usual one."""
    return scan.git(root, "config", "core.hooksPath").stdout.strip()


def state(path):
    """"none", "ours", "edited" (ours, with something added by hand) or "theirs"."""
    if not os.path.lexists(path):
        return "none"
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return "theirs"
    if text.startswith("#!/bin/sh\n" + START) and text.endswith(END + "\n") and text.count(END) == 1:
        return "ours"
    return "edited" if START in text else "theirs"


def sh_path(path):
    """A path the way git's own shell reads it, on Windows too (C:/Users/...)."""
    return shlex.quote(path.replace(os.sep, "/"))


def hook_text(lang):
    lost = words.say("en", "hook_lost"), words.say("ko", "hook_lost")
    return HOOK % {"start": START, "end": END, "mine": MINE, "kit": sh_path(os.path.abspath(__file__)),
                   "python": sh_path(sys.executable or "python3"), "lang": "--lang %s " % lang if lang else "",
                   "lost": " ".join(shlex.quote(t) for t in ((lost[1], lost[0]) if lang == "ko" else lost))}


def install(root, lang, asked, keep_mine):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    elsewhere = hooks_elsewhere(root)
    if elsewhere in ("/dev/null", os.devnull):
        # Some AI tools switch hooks off for the git they run. That's theirs to decide, not ours.
        again = ["install", words.home(root)] + (["--lang", asked] if asked else [])
        print(say("hook_switched_off", words.run_line("prepush.py", *again)), file=sys.stderr)
        return 2
    if elsewhere:
        # Husky and similar tools. That folder may be shared with others, so it's not ours to write in.
        line = "%s %s %srun \"$@\" || exit 1" % (sh_path(sys.executable or "python3"), sh_path(os.path.abspath(__file__)),
                                                "--lang %s " % asked if asked else "")
        print(say("hook_elsewhere", elsewhere, line), file=sys.stderr)
        return 2
    path = hook_file(root)
    mine = os.path.join(os.path.dirname(path), MINE)
    now = state(path)
    if now == "edited":
        print(say("hook_edited", words.home(os.path.normpath(path))), file=sys.stderr)
        return 2
    if now == "theirs":
        if not keep_mine:
            again = ["install", words.home(root), "--keep-mine"] + (["--lang", asked] if asked else [])
            print(say("hook_theirs", words.home(os.path.normpath(path)), words.run_line("prepush.py", *again)),
                  file=sys.stderr)
            return 2
        if os.path.lexists(mine):
            print(say("hook_two", words.home(os.path.normpath(mine))), file=sys.stderr)
            return 2
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Written in full next to the old one first, so a failure leaves the old one as it was.
    fresh = path + ".unveil-new"
    with open(fresh, "w", encoding="utf-8", newline="\n") as f:
        f.write(hook_text(asked))
    os.chmod(fresh, 0o755)
    if now == "theirs":
        os.rename(path, mine)
    os.replace(fresh, path)
    print(words.paint(say("hook_on"), "bold", "green"))
    if os.path.lexists(mine):
        print(say("hook_kept", MINE))
    print(say("hook_what"))
    print(say("hook_off_how", words.run_line("prepush.py", "remove", words.home(root),
                                             *(["--lang", asked] if asked else []))))
    return 0


def remove(root, lang):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    path = hook_file(root)
    now = state(path)
    if now == "edited":
        print(say("hook_edited", words.home(os.path.normpath(path))), file=sys.stderr)
        return 2
    if now != "ours":
        print(say("hook_none"))
        return 0
    mine = os.path.join(os.path.dirname(path), MINE)
    os.remove(path)
    if os.path.lexists(mine):
        os.rename(mine, path)
        print(say("hook_off_back"))
    else:
        print(say("hook_off"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check what a push would send, right before git sends it.")
    ap.add_argument("action", choices=["install", "remove", "run"], help="run is what the hook itself uses")
    ap.add_argument("rest", nargs="*", metavar="PROJECT", help="the project folder you push from")
    ap.add_argument("--keep-mine", action="store_true", help="there's a pre-push hook already: keep it, and run both")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_intermixed_args(argv)
    lang = words.pick(args.lang)
    if args.action == "run":
        return run(args.rest, lang)
    if len(args.rest) != 1:
        print(words.say(lang, "hook_which"), file=sys.stderr)
        return 2
    root = os.path.abspath(os.path.expanduser(args.rest[0]))
    if not os.path.isdir(root):
        print(words.say(lang, "no_folder", args.rest[0]), file=sys.stderr)
        return 2
    if not scan.is_git_top(root):
        print(words.say(lang, "hook_no_git", words.home(root)), file=sys.stderr)
        return 2
    try:
        return install(root, lang, lang if args.lang else None, args.keep_mine) if args.action == "install" \
            else remove(root, lang)
    except OSError as e:
        print(words.say(lang, "hook_failed", e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
