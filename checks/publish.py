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
# Template env files are useful in a public repo. Their content is still scanned.
SAFE_ENV_SUFFIXES = scan.SAFE_ENV_SUFFIXES
CRED_URL = re.compile(r"^[a-z][a-z0-9+.\-]*://[^/\s@]+@", re.I)


matches = scan.matches
read_patterns = scan.read_patterns


def git(cwd, *args, env=None):
    return subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True,
                          errors="replace", check=False, env=env)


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


def untracked_count(root):
    out = git(root, "ls-files", "-z", "--others", "--directory").stdout
    return len([p for p in out.split("\0") if p])


def select(root, files, allow, deny):
    """Split files into (included, excluded). excluded is a list of (path, reason)."""
    included, excluded = [], []
    for rel in files:
        full = os.path.join(root, rel)
        reason = None
        for pattern, why in deny:
            if matches(rel, pattern):
                if why == "environment file" and rel.endswith(SAFE_ENV_SUFFIXES):
                    continue
                reason = "denylist: %s (%s)" % (pattern, why)
                break
        if reason is None and allow is not None and not any(matches(rel, p) for p in allow):
            reason = "not in allowlist"
        if reason is None:
            if os.path.islink(full):
                reason = "symlink (not followed)"
            elif not os.path.exists(full):
                reason = "tracked but missing on disk"
            elif not os.path.isfile(full):
                reason = "not a regular file (submodule?)"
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


def inside(child, parent):
    child, parent = os.path.realpath(child), os.path.realpath(parent)
    return child == parent or child.startswith(parent.rstrip(os.sep) + os.sep)


def build_manifest(source, output, included, sizes, excluded, untracked, dirty, dry_run):
    lines = ["Unveil publish manifest", ""]
    lines.append("source: %s" % source)
    lines.append("copy:   %s%s" % (output, "  (dry run, nothing written)" if dry_run else ""))
    lines.append("")
    lines.append("Files to publish:")
    for rel in included:
        lines.append("  %10s  %s" % (human(sizes[rel]), rel))
    lines.append("")
    lines.append("Excluded:")
    for rel, why in excluded:
        lines.append("  %s  -- %s" % (rel, why))
    if not excluded:
        lines.append("  (none)")
    lines.append("")
    lines.append("Summary:")
    lines.append("  %d file(s), %s total" % (len(included), human(sum(sizes.values()))))
    lines.append("  %d tracked file(s) excluded" % len(excluded))
    counts = {}
    for _, why in excluded:
        counts[why] = counts.get(why, 0) + 1
    for why in sorted(counts):
        lines.append("    %3d  %s" % (counts[why], why))
    if untracked is not None:
        lines.append("  %d untracked or gitignored entr(ies) in the source were skipped" % untracked)
    if dirty:
        lines.append("  note: the source has uncommitted changes; the copy uses the files as they are on disk")
    return "\n".join(lines) + "\n"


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


def commit_count(path):
    r = git(path, "rev-list", "--count", "--all")
    return int(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip().isdigit() else 0


def do_push(args):
    if len(args.paths) != 1:
        print("--push takes one folder: the public copy you already made and reviewed.", file=sys.stderr)
        return 2
    if not args.i_reviewed_the_file_list:
        print("I stopped here to keep you safe: read the file list in the manifest first, then add "
              "--i-reviewed-the-file-list.", file=sys.stderr)
        return 2
    url = args.push
    if CRED_URL.match(url):
        print("I stopped here to keep you safe: the remote URL has a username or password in it. Use a plain URL "
              "and let git ask for credentials.", file=sys.stderr)
        return 2
    output = os.path.abspath(args.paths[0])
    if not scan.is_git_repo(output) or git(output, "rev-parse", "--show-toplevel").stdout.strip() \
            != os.path.realpath(output):
        print("I stopped here to keep you safe: %s is not a copy made by this script (no git repo at its top)." % output,
              file=sys.stderr)
        return 2
    n = commit_count(output)
    if n != 1:
        print("I stopped here to keep you safe: the copy should have exactly one commit, it has %d." % n, file=sys.stderr)
        return 2
    if git(output, "status", "--porcelain").stdout.strip():
        print("I stopped here to keep you safe: the copy has changes that aren't committed. Rerun publish.", file=sys.stderr)
        return 2
    if git(output, "remote").stdout.strip():
        print("I stopped here to keep you safe: the copy already has a remote set. Check `git remote -v` there.",
              file=sys.stderr)
        return 2
    lang = words.pick(args.lang)
    print(words.say(lang, "push_ok"))
    print(words.say(lang, "push_run"))
    print("  cd %s" % shlex.quote(output))
    print("  git remote add origin %s" % shlex.quote(url))
    print("  git push -u origin main")
    return 0


def do_publish(args):
    if len(args.paths) != 2:
        print("usage: publish.py SOURCE OUTPUT [--dry-run]", file=sys.stderr)
        return 2
    source = os.path.abspath(args.paths[0])
    output = os.path.abspath(args.paths[1])
    if not os.path.isdir(source):
        print("I couldn't find that folder: %s" % args.paths[0], file=sys.stderr)
        return 2
    if inside(output, source):
        print("I stopped here to keep you safe: the output folder is inside the source. Pick a folder outside it.",
              file=sys.stderr)
        return 2
    if inside(source, output):
        print("I stopped here to keep you safe: the source is inside the output folder.", file=sys.stderr)
        return 2
    if os.path.exists(output) and (not os.path.isdir(output) or os.listdir(output)):
        print("I stopped here to keep you safe: %s exists and isn't an empty folder." % output, file=sys.stderr)
        return 2
    manifest_path = args.manifest or (output.rstrip(os.sep) + ".PUBLISH_MANIFEST.txt")
    if inside(manifest_path, source) or inside(manifest_path, output):
        print("I stopped here to keep you safe: the manifest must go outside both the source and the copy.", file=sys.stderr)
        return 2

    deny = list(DEFAULT_DENY)
    if args.deny:
        deny += [(p, "your denylist") for p in read_patterns(args.deny)]
    allow = read_patterns(args.allow) if args.allow else None

    files, is_git = candidate_files(source)
    included, excluded = select(source, files, allow, deny)
    if not included:
        print("Every file ended up on the leave-out list, so there's nothing to share yet. Nothing was written.", file=sys.stderr)
        return 2

    name, email = author_from(args, source)
    if not args.dry_run and not (name and email):
        print("Whose name goes on it? Pass --author-name and --author-email. A GitHub noreply "
              "address keeps your real email out of the public history.", file=sys.stderr)
        return 2

    # Scan exactly the files that would be copied. Read-only on the source.
    # gitleaks isn't used here: it can't be pointed at an explicit file list.
    findings = scan.scan_paths(source, included, scan.load_ignore(source))
    lang = words.pick(args.lang)
    if findings:
        print(words.say(lang, "pause"))
        print(scan.report(findings, history=False, closing=words.say(lang, "pause_close"), lang=lang), end="")
        return 1

    sizes = {rel: os.path.getsize(os.path.join(source, rel)) for rel in included}
    untracked = untracked_count(source) if is_git else None
    dirty = bool(is_git and git(source, "status", "--porcelain", "--untracked-files=no").stdout.strip())
    text = build_manifest(source, output, included, sizes, excluded, untracked, dirty, args.dry_run)

    if args.dry_run:
        print(text, end="")
        print("\n" + words.say(lang, "dry_run"))
        return 0

    created = not os.path.exists(output)
    try:
        os.makedirs(output, exist_ok=True)
        for rel in included:
            dst = os.path.join(output, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(source, rel), dst)
            shutil.copymode(os.path.join(source, rel), dst)
        make_commit(output, included, name, email, args.message)
    except (OSError, RuntimeError) as e:
        print("Something went wrong while making the copy, so I stopped. Nothing was pushed. Details: %s" % e, file=sys.stderr)
        if created:
            shutil.rmtree(output, ignore_errors=True)
        return 2

    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(text, end="")
    print("\n" + words.say(lang, "signed_as", name, email))
    print(words.say(lang, "list_saved", manifest_path))
    print("")
    print(words.say(lang, "copy_ready", len(included), output))
    print(words.say(lang, "copy_look"))
    print(words.say(lang, "copy_last"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make a public copy of a project with one fresh commit.")
    ap.add_argument("paths", nargs="+", help="SOURCE OUTPUT, or just OUTPUT with --push")
    ap.add_argument("--dry-run", action="store_true", help="show what would be copied, write nothing")
    ap.add_argument("--allow", metavar="FILE", help="only publish files matching these globs (one per line)")
    ap.add_argument("--deny", metavar="FILE", help="extra globs to leave out (one per line)")
    ap.add_argument("--author-name")
    ap.add_argument("--author-email")
    ap.add_argument("--message", default="Initial public release", help="commit message")
    ap.add_argument("--manifest", metavar="PATH", help="where to write the manifest "
                    "(default: next to OUTPUT, never inside it)")
    ap.add_argument("--push", metavar="REMOTE_URL", help="print the push commands for a reviewed copy")
    ap.add_argument("--i-reviewed-the-file-list", action="store_true")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    if args.push:
        return do_push(args)
    if args.i_reviewed_the_file_list:
        print("--i-reviewed-the-file-list only means something with --push.", file=sys.stderr)
        return 2
    return do_publish(args)


if __name__ == "__main__":
    sys.exit(main())
