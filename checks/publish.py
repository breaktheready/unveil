#!/usr/bin/env python3
"""Make a public copy of a project without touching the original.

    python3 checks/publish.py SOURCE OUTPUT [--dry-run] [--allow FILE] [--deny FILE]
                              [--author-name NAME --author-email EMAIL]
    python3 checks/publish.py OUTPUT --push REMOTE_URL --i-reviewed-the-file-list

First form: pick the files to publish (tracked by git, minus a denylist),
scan them with scan.py, copy them into OUTPUT and make one fresh commit there.
The file list goes to OUTPUT.PUBLISH_MANIFEST.txt next to the copy, not inside.

Second form never pushes. It checks the copy and prints the git commands for
you to run yourself. This script makes no network calls.

Exit codes: 0 = ok, 1 = scan found something (nothing was written),
2 = usage error or refused.
"""
import argparse
import fnmatch
import os
import re
import shlex
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan  # noqa: E402
import words  # noqa: E402

# (pattern, reason). A pattern ending in "/" matches a directory anywhere in the path.
# Other patterns match the full relative path or just the file name.
DEFAULT_DENY = [
    (".git/", "git internals"),
    ("node_modules/", "dependencies folder"),
    (".env", "environment file"), (".env*", "environment file"),
    ("*.pem", "key or certificate"), ("*.key", "key file"),
    ("*.p12", "key bundle"), ("*.pfx", "key bundle"),
    ("id_rsa*", "SSH key"), ("id_ed25519*", "SSH key"), ("id_ecdsa*", "SSH key"),
    ("credentials.json", "credentials file"), ("service-account*.json", "cloud service account"),
    (".npmrc", "npm config (may hold a token)"), (".pypirc", "PyPI config (may hold a token)"),
    (".netrc", "login file"),
    ("*.sqlite", "database file"), ("*.sqlite3", "database file"), ("*.db", "database file"),
    (".DS_Store", "macOS folder metadata"),
    (".unveilignore", "kit file (review decisions)"),
    (".unveil/", "Unveil itself"),
]
# Every private kind of file in rules.py stays home too, so a new one there needs nothing here.
DEFAULT_DENY += [entry for entry in scan.RISKY_FILENAMES if entry not in DEFAULT_DENY]
# Template env files are useful in a public repo. Their content is still scanned.
SAFE_ENV_SUFFIXES = scan.SAFE_ENV_SUFFIXES
CRED_URL = re.compile(r"^[a-z][a-z0-9+.\-]*://[^/\s@]+@", re.I)


YOURS = "your leave-out list"
matches = scan.matches
read_patterns = scan.read_patterns


def git(cwd, *args, env=None):
    return subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False, env=env)


def candidate_files(root):
    """Tracked files if this is a git repo (so gitignored files never come along)."""
    if scan.is_git_repo(root):
        out = git(root, "ls-files", "-z", "--cached").stdout
        return sorted(set(p for p in out.split("\0") if p)), True
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for fn in filenames:
            files.append(os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/"))
    return sorted(files), False


def untracked_files(root):
    out = git(root, "ls-files", "-z", "--others", "--directory").stdout
    # .unveil is the kit, and .unveilignore is the person's notes for it. Neither
    # ever goes out, so listing them as "add it if it should go out" only confuses.
    return [p for p in out.split("\0") if p and p.rstrip("/") not in (".unveil", ".unveilignore")]


def untracked_count(root):
    return len(untracked_files(root))


def select(root, files, allow, deny, lang="en"):
    """Split files into (included, excluded). excluded is a list of (path, reason)."""
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    included, excluded = [], []
    for rel in files:
        full = os.path.join(root, rel)
        reason = None
        for pattern, why in deny:
            if matches(rel, pattern):
                if why == "environment file" and rel.endswith(SAFE_ENV_SUFFIXES):
                    continue
                reason = say("why_yours") if why == YOURS else say("why_always", words.what(lang, why))
                break
        if reason is None and allow is not None and not any(matches(rel, p) for p in allow):
            reason = say("why_not_allowed")
        if reason is None:
            if os.path.islink(full):
                reason = say("why_symlink")
            elif not os.path.exists(full):
                reason = say("why_missing")
            elif not os.path.isfile(full):
                reason = say("why_odd")
        if reason:
            excluded.append((rel, reason))
        else:
            included.append(rel)
    return included, excluded


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0


inside = scan.inside


def count(lang, n, one, many):
    return words.say(lang, one) if n == 1 else words.say(lang, many, n)


def build_manifest(source, output, included, sizes, excluded, untracked, dirty, dry_run, lang="en"):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    lines = [say("pub_title"), ""]
    lines.append(say("pub_source", words.home(source)))
    lines.append(say("pub_copy", words.home(output)) + (say("pub_preview") if dry_run else ""))
    lines.append("")
    lines.append(say("pub_files"))
    for rel in included:
        lines.append("  %10s  %s" % (human(sizes[rel]), rel))
    lines.append("")
    lines.append(say("pub_left"))
    for rel, why in excluded:
        lines.append("  %s  -- %s" % (rel, why))
    if not excluded:
        lines.append(say("pub_none"))
    lines.append("")
    lines.append(say("pub_summary"))
    lines.append(say("pub_n_files", count(lang, len(included), "pub_file_one", "pub_file_many"),
                     human(sum(sizes.values()))))
    lines.append(say("pub_n_left", count(lang, len(excluded), "pub_file_one", "pub_file_many")))
    if untracked:
        names = untracked if isinstance(untracked, list) else []
        n = len(names) if names else untracked
        lines.append(say("pub_untracked_one" if n == 1 else "pub_untracked",
                         count(lang, n, "pub_entry_one", "pub_entry_many")))
        if names:
            shown = ", ".join(names[:5]) + (" …" if len(names) > 5 else "")
            lines.append("    " + shown)
            lines.append(say("pub_untracked_hint"))
    if dirty:
        lines.append(say("pub_dirty"))
    return "\n".join(lines) + "\n"


def dressed(text, lang):
    """The file list as printed to a terminal: headings in bold. The saved file stays plain."""
    heads = {words.say(lang, k) for k in ("pub_title", "pub_files", "pub_left", "pub_summary")}
    return "\n".join(words.paint(l, "bold") if l in heads else l for l in text.split("\n"))


def author_from(args, source):
    name = args.author_name or git(source, "config", "user.name").stdout.strip()
    email = args.author_email or git(source, "config", "user.email").stdout.strip()
    return name, email


def make_commit(output, files, name, email, message):
    env = dict(os.environ)
    env.update({"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email,
                "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email})
    steps = [
        ["init", "-q", "--template="],
        ["symbolic-ref", "HEAD", "refs/heads/main"],
        # --force: a copied .gitignore must not silently drop files that are in the manifest.
        ["add", "-A", "--force"],
        ["-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
         "commit", "-q", "--no-verify", "-m", message],
    ]
    for step in steps:
        r = git(output, *step, env=env)
        if r.returncode != 0:
            raise RuntimeError("git %s failed: %s" % (step[0] if step[0] != "-c" else "commit",
                                                    r.stderr.strip()))
    tracked = set(p for p in git(output, "ls-files", "-z").stdout.split("\0") if p)
    if tracked != set(files):
        raise RuntimeError("the commit doesn't match the file list (%d vs %d files)"
                           % (len(tracked), len(files)))
    ignore_run_leftovers(output)


# Files a computer leaves behind when you open or run the copy to look around.
# They go in the copy's own .git/info/exclude, which is never published, so
# trying the app before pushing doesn't count as changing the copy.
RUN_LEFTOVERS = ["__pycache__/", "*.pyc", ".DS_Store", "Thumbs.db", "desktop.ini"]


def ignore_run_leftovers(output):
    info = os.path.join(output, ".git", "info")
    os.makedirs(info, exist_ok=True)
    with open(os.path.join(info, "exclude"), "a", encoding="utf-8", newline="\n") as f:
        f.write("# Left behind by running or opening the copy; never published.\n")
        f.write("\n".join(RUN_LEFTOVERS) + "\n")


def commit_count(path):
    r = git(path, "rev-list", "--count", "--all")
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else 0


def manifest_source(path):
    """The project a manifest was made from, from its "Your project:" line."""
    heads = [words.WORDS[l]["pub_source"].split("%s")[0] for l in words.LANGS] + ["Source:"]
    try:
        with open(path, encoding="utf-8") as f:
            for raw in f:
                line = raw.rstrip("\n")
                for head in heads:
                    if line.startswith(head):
                        return os.path.expanduser(line[len(head):].strip())
    except OSError:
        pass
    return None


def same_place(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def made_from(output, source, manifest_path):
    """True when OUTPUT's file list says it was made from SOURCE."""
    made = manifest_source(manifest_path)
    return bool(made) and same_place(made, source)


def why_not_again(output, source, manifest_path):
    """The reason an existing folder can't be swapped for a fresh copy, or None when it can.

    Only an earlier clean copy of this same project that never went online is
    replaced. If someone changed files in it, it is kept aside, not deleted.
    """
    if not made_from(output, source, manifest_path) or not scan.is_git_repo(output) \
            or not scan.is_git_top(output):
        return "again_not_ours"
    if git(output, "remote").stdout.strip():
        return "again_online"
    if commit_count(output) != 1:
        return "again_versions"
    return None


def has_own_files(copy):
    """True if anything in the copy was changed or added by hand, ignored files included
    (a .env made while trying the app). Leftovers from just running it don't count."""
    out = git(copy, "status", "--porcelain", "--ignored", "--untracked-files=all").stdout
    for line in out.splitlines():
        path = line[3:].strip().strip('"').rstrip("/")
        parts = path.split("/")
        if line.startswith("!!") and any(fnmatch.fnmatch(part, pat.rstrip("/"))
                                         for part in parts for pat in RUN_LEFTOVERS):
            continue
        if path:
            return True
    return False


def aside_name(output):
    """A free folder name next to OUTPUT for an earlier copy someone changed by hand."""
    base = output.rstrip(os.sep) + "-earlier"
    n, name = 1, base
    while os.path.exists(name):
        n += 1
        name = "%s-%d" % (base, n)
    return name


def stop(lang, key, *a):
    print(words.say(lang, "stop", words.say(lang, key, *a)), file=sys.stderr)
    return 2


def do_push(args):
    lang = words.pick(args.lang)
    if len(args.paths) != 1:
        print(words.say(lang, "stop_one_folder"), file=sys.stderr)
        return 2
    if not args.i_reviewed_the_file_list:
        return stop(lang, "stop_review_first")
    url = args.push
    if CRED_URL.match(url):
        return stop(lang, "stop_cred_url")
    output = os.path.abspath(os.path.expanduser(args.paths[0]))
    if not scan.is_git_repo(output) or not scan.is_git_top(output):
        return stop(lang, "stop_not_copy", words.home(output))
    n = commit_count(output)
    if n != 1:
        return stop(lang, "stop_commits", n)
    if git(output, "status", "--porcelain").stdout.strip():
        return stop(lang, "stop_changed")
    if git(output, "remote").stdout.strip():
        return stop(lang, "stop_has_remote")
    print(words.paint(words.say(lang, "push_ok"), "bold", "green"))
    shown = words.home(output)
    if url == "desktop":
        where = shown
        if shown.startswith("~/") and "/" not in shown[2:]:
            where = words.say(lang, "in_home", shown[2:])
        print(words.say(lang, "push_desktop", where))
        return 0
    print(words.say(lang, "push_run"))
    print("  cd %s" % (shown if shown.startswith("~/") and shlex.quote(shown[2:]) == shown[2:]
                       else shlex.quote(output)))
    print("  git remote add origin %s" % shlex.quote(url))
    print("  git push -u origin main")
    return 0


def do_publish(args):
    lang = words.pick(args.lang)
    if len(args.paths) != 2:
        print(words.say(lang, "stop_usage"), file=sys.stderr)
        return 2
    source = os.path.abspath(os.path.expanduser(args.paths[0]))
    output = os.path.abspath(os.path.expanduser(args.paths[1]))
    if not os.path.isdir(source):
        print(words.say(lang, "stop_no_folder", args.paths[0]), file=sys.stderr)
        return 2
    if inside(output, source):
        return stop(lang, "stop_out_inside")
    if inside(source, output):
        return stop(lang, "stop_src_inside")
    manifest_path = args.manifest or (output.rstrip(os.sep) + ".PUBLISH_MANIFEST.txt")
    if inside(manifest_path, source) or inside(manifest_path, output):
        return stop(lang, "stop_manifest")
    replacing = keep_aside = False
    if os.path.exists(output) and (not os.path.isdir(output) or os.listdir(output)):
        if not args.again:
            if made_from(output, source, manifest_path) and os.path.isdir(output):
                # Not a safety stop: the copy is just already there.
                print(words.say(lang, "stop_not_empty_ours", words.home(output)), file=sys.stderr)
                return 2
            return stop(lang, "stop_not_empty", words.home(output))
        problem = why_not_again(output, source, manifest_path)
        if problem:
            return stop(lang, problem, words.home(output))
        replacing = True
        keep_aside = has_own_files(output)

    deny = list(DEFAULT_DENY)
    if args.deny and not os.path.isfile(args.deny):
        print(words.say(lang, "no_deny_file", args.deny), file=sys.stderr)
        return 2
    if args.deny:
        deny += [(p, YOURS) for p in read_patterns(args.deny)]
    allow = read_patterns(args.allow) if args.allow else None

    files, is_git = candidate_files(source)
    included, excluded = select(source, files, allow, deny, lang)
    if not included:
        print(words.say(lang, "stop_all_left"), file=sys.stderr)
        return 2

    name, email = author_from(args, source)
    if not args.dry_run and not (name and email):
        print(words.say(lang, "stop_author"), file=sys.stderr)
        return 2

    # Scan exactly the files that would be copied. Read-only on the source.
    # gitleaks isn't used here: it can't be pointed at an explicit file list.
    ignore = scan.load_ignore(source)
    findings = scan.scan_paths(source, included, ignore)
    skipped = scan.skipped_files(source, included, ignore)
    if findings:
        print(words.paint(words.say(lang, "pause"), "bold"))
        print(scan.report(findings, history=False, closing=words.say(lang, "pause_close"), lang=lang,
                          skipped=skipped), end="")
        return 1

    sizes = {rel: os.path.getsize(os.path.join(source, rel)) for rel in included}
    untracked = untracked_files(source) if is_git else None
    dirty = bool(is_git and git(source, "status", "--porcelain", "--untracked-files=no").stdout.strip())
    text = build_manifest(source, output, included, sizes, excluded, untracked, dirty, args.dry_run, lang)

    if args.dry_run:
        print(dressed(text, lang), end="")
        print("\n" + "\n".join(scan.skipped_note(skipped, lang) + [words.paint(words.say(lang, "dry_run"), "green")]))
        return 0

    # A fresh copy is built next to the old one first. The old one moves only once
    # the new one is complete, so a failure or Ctrl+C leaves it as it was.
    target = output + ".unveil-new" if replacing else output
    if replacing and os.path.exists(target):
        scan.remove_tree(target)
    created = not os.path.exists(target)
    old = None
    try:
        os.makedirs(target, exist_ok=True)
        for rel in included:
            dst = os.path.join(target, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(source, rel), dst)
            shutil.copymode(os.path.join(source, rel), dst)
        make_commit(target, included, name, email, args.message or words.say(lang, "commit_msg"))
        if replacing:
            old = aside_name(output) if keep_aside else output + ".unveil-old"
            if os.path.exists(old):
                scan.remove_tree(old)
            os.rename(output, old)
            os.rename(target, output)
    except (OSError, RuntimeError, KeyboardInterrupt) as e:
        if old and os.path.exists(old) and not os.path.exists(output):
            try:
                os.rename(old, output)  # put the old copy back where it was
            except OSError:
                pass
        # Drop the half-made copy, unless it's all there is where the copy should be.
        if os.path.exists(target) and (os.path.exists(output) if replacing else created):
            scan.remove_tree(target)
        if isinstance(e, KeyboardInterrupt):
            raise
        print(words.say(lang, "stop_broke", e), file=sys.stderr)
        return 2
    if replacing and not keep_aside:
        scan.remove_tree(old)

    with open(manifest_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    paint = words.paint
    print(dressed(text, lang), end="")
    print("\n" + paint(words.say(lang, "signed_as", name, email), "dim"))
    print(paint(words.say(lang, "list_saved", words.home(manifest_path)), "dim"))
    print("")
    for line in scan.skipped_note(skipped, lang):
        print(line)
    if replacing:
        print(words.say(lang, "copy_kept_aside", words.home(old)) if keep_aside
              else words.say(lang, "copy_replaced"))
    print(paint(words.say(lang, "copy_ready", count(lang, len(included), "pub_file_one", "pub_file_many"),
                          words.home(output)), "bold", "green"))
    print(words.say(lang, "copy_look"))
    print(paint(words.say(lang, "copy_last"), "green"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make a public copy of a project with one fresh commit.")
    ap.add_argument("paths", nargs="+", help="SOURCE OUTPUT, or just OUTPUT with --push")
    ap.add_argument("--dry-run", action="store_true", help="show what would be copied, write nothing")
    ap.add_argument("--allow", metavar="FILE", help="only publish files matching these globs (one per line)")
    ap.add_argument("--deny", metavar="FILE", help="extra globs to leave out (one per line)")
    ap.add_argument("--author-name")
    ap.add_argument("--author-email")
    ap.add_argument("--message", help="commit message (default: a plain first-release line)")
    ap.add_argument("--manifest", metavar="PATH", help="where to write the manifest "
                    "(default: next to OUTPUT, never inside it)")
    ap.add_argument("--push", metavar="REMOTE_URL", help="print the push steps for a reviewed copy "
                    "(a GitHub address, or 'desktop' for GitHub Desktop)")
    ap.add_argument("--i-reviewed-the-file-list", action="store_true")
    ap.add_argument("--again", action="store_true", help="replace the clean copy made earlier from this "
                    "project, if it never went online and has no changes of its own")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    if args.push:
        return do_push(args)
    if args.i_reviewed_the_file_list:
        print(words.say(words.pick(args.lang), "stop_flag_alone"), file=sys.stderr)
        return 2
    return do_publish(args)


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
