#!/usr/bin/env python3
"""Find things you probably don't want to publish.

Scans the current files and the full git history of a project and reports
what it found, with secret values masked. Standard library only.

    python3 checks/scan.py PATH [--json] [--no-history] [--deny FILE] [--lang ko]

Findings that the clean copy leaves behind by itself (things only in old
versions, files like .env, files in the --deny list) are shown in their own
group and don't need anything from the person.

Exit codes: 0 = nothing that needs the person, 1 = findings to look at,
2 = usage or runtime error.
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words  # noqa: E402

MAX_FILE_BYTES = 2 * 1024 * 1024

# (rule id, what it is, regex). Group 1, if present, is the part to mask.
CONTENT_RULES = [
    ("private-key", "private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("aws-access-key", "AWS access key", r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b"),
    ("github-token", "GitHub token", r"\b((?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b"),
    ("anthropic-key", "Anthropic API key", r"\b(sk-ant-[A-Za-z0-9_\-]{20,})"),
    ("openrouter-key", "OpenRouter API key", r"\b(sk-or-[A-Za-z0-9_\-]{20,})"),
    # DeepSeek, Qwen and a few others share this shape (sk- and 32 hex characters),
    # so say "AI service" rather than send someone to the wrong site to turn it off.
    ("ai-service-key", "AI service API key", r"\b(sk-[0-9a-f]{32})(?![A-Za-z0-9_\-])"),
    ("openai-key", "OpenAI API key",
     r"\b(sk-(?!ant-|or-|[0-9a-f]{32}(?![A-Za-z0-9_\-]))(?:proj-)?[A-Za-z0-9_\-]{20,})"),
    # Google AI Studio has made keys that start with "AQ." since mid-2026; older ones start with "AIza".
    ("google-api-key", "Google API key",
     r"(?<![A-Za-z0-9_\-])(AIza[0-9A-Za-z_\-]{35}|AQ\.[0-9A-Za-z_\-]{40,})(?![A-Za-z0-9_\-])"),
    ("supabase-key", "Supabase secret key", r"\b(sb_secret_[A-Za-z0-9_\-]{20,}|sbp_[0-9a-f]{40})"),
    ("huggingface-token", "Hugging Face token", r"\b(hf_[A-Za-z0-9]{30,})\b"),
    ("groq-key", "Groq API key", r"\b(gsk_[A-Za-z0-9]{40,})\b"),
    ("xai-key", "xAI API key", r"\b(xai-[A-Za-z0-9]{40,})\b"),
    ("npm-token", "npm token", r"\b(npm_[A-Za-z0-9]{36})\b"),
    ("gitlab-token", "GitLab token", r"\b(glpat-[A-Za-z0-9_\-]{20,})"),
    ("sendgrid-key", "SendGrid API key", r"\b(SG\.[A-Za-z0-9_\-]{22}\.[A-Za-z0-9_\-]{43})"),
    ("slack-token", "Slack token", r"\b(xox[abposr]-[A-Za-z0-9\-]{10,})"),
    # Anyone who has one of these addresses can post to the channel, so its last part is a secret.
    ("webhook-url", "Discord or Slack webhook address",
     r"(?:\bdiscord(?:app)?\.com/api/(?:v\d+/)?webhooks/\d+/|\bhooks\.slack\.com/(?:services|workflows|triggers)/)"
     r"([A-Za-z0-9_\-/]{20,})"),
    ("stripe-key", "Stripe live key", r"\b((?:sk|rk)_live_[A-Za-z0-9]{20,})"),
    ("stripe-test-key", "Stripe test key", r"\b((?:sk|rk)_test_[A-Za-z0-9]{20,})"),
    ("telegram-bot-token", "Telegram bot token", r"\b(\d{8,10}:[A-Za-z0-9_\-]{35})\b"),
    ("jwt", "JSON web token", r"\b(eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,})"),
    ("url-credentials", "password inside a web address", r"[a-z][a-z0-9+.\-]*://[^/\s:@]+:([^/\s:@]{4,})@"),
    ("assigned-secret", "password or secret in the code",
     r"""(?i)\b[\w.\-]*(?:api[_\-]?key|secret|token|passwd|password)[\w.\-]*\s*[:=]\s*["']([^"'\s$<{]{8,})["']"""),
    ("private-ip", "private network address",
     r"\b((?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3})\b"),
    ("home-path", "folder path with your username",
     r"(/Users/[^/\s\"'`]+/|/home/[^/\s\"'`]+/|[A-Za-z]:\\\\?Users\\\\?[^\\\s\"'`]+)"),
    ("email", "email address", r"\b([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b"),
    # Phone numbers: +country style, Korean mobiles, and (415) 555-0134 / 415-555-0134 style.
    ("phone-number", "phone number",
     r"(?<![\w.\-+])(\+\d{1,3}[ .\-]?\(?\d{1,4}\)?[ .\-]\d{3,4}[ .\-]\d{3,4}"
     r"|01[016789][ .\-]?\d{3,4}[ .\-]?\d{4}|0\d{1,2}-\d{3,4}-\d{4}"
     r"|\(\d{3}\) ?\d{3}[\-.]\d{4}|\d{3}[\-.]\d{3}[\-.]\d{4})(?![\w.\-])"),
]
COMPILED = [(rid, desc, re.compile(rx)) for rid, desc, rx in CONTENT_RULES]

# Secrets get masked. The rest (IPs, paths, emails) are shown so you can judge them.
MASKED_RULES = {
    "private-key", "aws-access-key", "github-token", "anthropic-key", "openai-key", "openrouter-key",
    "ai-service-key", "supabase-key", "huggingface-token", "groq-key", "xai-key",
    "npm-token", "gitlab-token", "sendgrid-key", "webhook-url",
    "google-api-key", "slack-token", "stripe-key", "stripe-test-key", "telegram-bot-token", "jwt",
    "url-credentials", "assigned-secret",
}

RISKY_FILENAMES = [
    (".env", "environment file"), (".env.*", "environment file"),
    ("*.pem", "key or certificate"), ("*.key", "key file"), ("*.p12", "key bundle"),
    ("*.pfx", "key bundle"), ("id_rsa", "SSH private key"), ("id_ed25519", "SSH private key"),
    ("id_ecdsa", "SSH private key"), ("credentials.json", "credentials file"),
    ("service-account*.json", "cloud service account"), (".npmrc", "npm config (may hold a token)"),
    (".pypirc", "PyPI config (may hold a token)"), ("*.sqlite", "database file"),
    ("*.sqlite3", "database file"), ("*.db", "database file"), (".netrc", "login file"),
]
SAFE_ENV_SUFFIXES = (".example", ".sample", ".template", ".dist")

EMAIL_ALLOW = re.compile(r"(?i)(noreply|no-reply)@|@(example\.(com|org|net)|users\.noreply\.github\.com|localhost)$|\.(test|example|invalid|localhost)$")
HOME_PATH_ALLOW = re.compile(r"(?i)/(Users|home)/(you|user|username|me|runner|<[^>]+>|\$\w+|\{[^}]+\})/")


def mask(value):
    if len(value) <= 8:
        return "*" * len(value)
    return "%s…(%d chars)" % (value[:4], len(value))


# Obvious placeholders: 555 numbers and runs of one digit.
PHONE_ALLOW = re.compile(r"(?:^|\D)555\D?01\d\d|(\d)(?:\D?\1){6,}")


def is_allowed(rule_id, value):
    if rule_id == "phone-number":
        return bool(PHONE_ALLOW.search(value))
    if rule_id == "email":
        return bool(EMAIL_ALLOW.search(value))
    if rule_id == "home-path":
        return bool(HOME_PATH_ALLOW.search(value))
    return False


def scan_text(text, path, where, ignore):
    found = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for rule_id, desc, rx in COMPILED:
            for m in rx.finditer(line):
                value = m.group(1) if m.groups() else m.group(0)
                if is_allowed(rule_id, value) or ignored(ignore, rule_id, path):
                    continue
                shown = mask(value) if rule_id in MASKED_RULES else value
                found.append({"rule": rule_id, "what": desc, "path": path,
                              "line": lineno, "where": where, "match": shown})
    return found


def risky_name(path):
    name = os.path.basename(path)
    if name.endswith(SAFE_ENV_SUFFIXES):
        return None
    for pattern, desc in RISKY_FILENAMES:
        if fnmatch.fnmatch(name, pattern):
            return desc
    return None


def jpeg_has_gps(data):
    # Exif lives near the start. Look for the GPS IFD pointer tag (0x8825) in either byte order.
    head = data[:65536]
    return head[:2] == b"\xff\xd8" and b"Exif" in head and (b"\x88\x25" in head or b"\x25\x88" in head)


def matches(rel, pattern):
    """Glob match used by --deny. A pattern ending in "/" matches a folder anywhere in the path.
    Other patterns match the full relative path or just the file name."""
    parts = rel.split("/")
    if pattern.endswith("/"):
        d = pattern.rstrip("/")
        return any(fnmatch.fnmatch(p, d) for p in parts[:-1]) or any(
            fnmatch.fnmatch("/".join(parts[:i]), d) for i in range(1, len(parts)))
    return fnmatch.fnmatch(rel, pattern) or fnmatch.fnmatch(parts[-1], pattern)


def read_text(path):
    """A small text file a person wrote, whatever wrote it.

    Windows PowerShell 5.1 saves `echo notes.md > leave-out.txt` as UTF-16,
    and Notepad can add a UTF-8 BOM. Read both, so a list written by hand
    works the same everywhere.
    """
    with open(path, "rb") as f:
        data = f.read()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    return data.decode("utf-8-sig")


def read_patterns(path):
    out = []
    for raw in read_text(path).splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


def stays_behind(f, deny=()):
    """True if the clean copy leaves this finding behind without anyone doing anything."""
    path = f.get("path") or ""
    return ((f["where"] != "files" and not f.get("unopened")) or bool(risky_name(path)) or "node_modules" in path.split("/")
            or any(matches(path, p) for p in deny))


def load_ignore(root):
    """.unveilignore: one entry per line, either 'path-glob' or 'rule-id:path-glob'."""
    entries = []
    p = os.path.join(root, ".unveilignore")
    if os.path.isfile(p):
        for raw in read_text(p).splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            rule, _, glob = line.rpartition(":") if ":" in line and not line.startswith("/") else ("", "", line)
            entries.append((rule or None, glob))
    return entries


def ignored(entries, rule_id, path):
    for rule, glob in entries:
        if (rule is None or rule == rule_id) and fnmatch.fnmatch(path, glob):
            return True
    return False


def git(root, *args):
    # git speaks UTF-8 (file names, diffs). Say so, or Windows reads it in its old code page.
    return subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False)


def same_path(a, b):
    """True if two paths name the same folder. On Windows git says C:/x where Python says C:\\x."""
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def inside(child, parent):
    """True if child is parent or somewhere under it."""
    child, parent = os.path.normcase(os.path.realpath(child)), os.path.normcase(os.path.realpath(parent))
    return child == parent or child.startswith(parent.rstrip(os.sep) + os.sep)


def remove_tree(path):
    """Delete a folder. On Windows, git marks its own files read-only, so lift that first."""
    def retry(func, p, _exc):
        # Only a failed delete is worth a second try; anything else is left as is.
        if func not in (os.unlink, os.remove, os.rmdir):
            return
        try:
            os.chmod(p, os.stat(p).st_mode | stat.S_IWRITE)
            func(p)
        except Exception:
            pass
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=retry)
    else:
        shutil.rmtree(path, onerror=retry)


def is_git_top(path):
    """True if path is the top folder of its own git project (not a folder inside another one)."""
    top = git(path, "rev-parse", "--show-toplevel")
    return top.returncode == 0 and bool(top.stdout.strip()) and same_path(top.stdout.strip(), path)


def is_git_repo(root):
    return git(root, "rev-parse", "--is-inside-work-tree").stdout.strip() == "true"


# Where Unveil itself lives when the AI downloads it into the user's project.
KIT_DIR = ".unveil"


def is_kit_path(rel):
    return rel == KIT_DIR or rel.startswith(KIT_DIR + "/")


def list_files(root):
    if is_git_repo(root):
        out = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout
        return sorted(set(p for p in out.split("\0") if p and not is_kit_path(p.rstrip("/"))))
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", ".venv", "__pycache__")
                       and not (dirpath == root and d == KIT_DIR)]
        for fn in filenames:
            files.append(os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/"))
    return sorted(files)


def too_big(root, rel):
    """True if the file is there now but over the size this script opens."""
    full = os.path.join(root, rel or "")
    return os.path.isfile(full) and os.path.getsize(full) > MAX_FILE_BYTES


def skipped_files(root, rels, ignore, deny=()):
    """Files that would go out but were too big to open. The report names them, so nobody takes
    "All clear" as a word about them. A "big-file:path" line in .unveilignore settles one."""
    return [rel for rel in rels if too_big(root, rel) and not ignored(ignore, "big-file", rel)
            and not stays_behind({"path": rel, "where": "files"}, deny)]


def scan_files(root, ignore):
    return scan_paths(root, list_files(root), ignore)


def scan_paths(root, rels, ignore):
    """Scan an explicit list of paths (relative to root). Used by publish.py."""
    found = []
    for rel in rels:
        if rel == ".unveilignore":
            continue
        full = os.path.join(root, rel)
        if not os.path.isfile(full):
            continue
        kind = risky_name(rel)
        if kind and not ignored(ignore, "risky-file", rel):
            found.append({"rule": "risky-file", "what": kind, "path": rel, "line": None,
                          "where": "files", "match": os.path.basename(rel)})
        if too_big(root, rel):
            continue
        with open(full, "rb") as f:
            data = f.read()
        if rel.lower().endswith((".jpg", ".jpeg")) and jpeg_has_gps(data):
            if not ignored(ignore, "photo-gps", rel):
                found.append({"rule": "photo-gps", "what": "photo with GPS location", "path": rel,
                              "line": None, "where": "files", "match": "EXIF GPS"})
            continue
        if b"\0" in data[:8192]:
            continue
        found += scan_text(data.decode("utf-8", errors="replace"), rel, "files", ignore)
    return found


def scan_history(root, ignore, current):
    """Lines that were ever added in any commit. Only reports what the current files don't already show."""
    if not is_git_repo(root):
        return []
    # Ask for the a/ and b/ prefixes: with diff.noprefix in someone's git settings
    # they'd be missing, and every old key would be skipped without a word.
    log = git(root, "log", "--all", "-p", "-U0", "--no-color", "--no-ext-diff",
              "--src-prefix=a/", "--dst-prefix=b/", "--format=commit %H", "--diff-filter=AM")
    if log.returncode != 0:
        return []
    seen = {(f["rule"], f["path"], f["match"]) for f in current}
    found, commit, path, added = [], None, None, []

    def flush():
        if commit and path and added:
            for f in scan_text("\n".join(added), path, "history", ignore):
                key = (f["rule"], f["path"], f["match"])
                if key in seen:
                    continue
                seen.add(key)
                f["line"] = None
                f["where"] = "history (commit %s)" % commit[:10]
                if too_big(root, path):
                    f["unopened"] = True  # it may still be in today's file, which nobody opened
                found.append(f)

    for line in log.stdout.splitlines():
        if line.startswith("commit "):
            flush(); commit, path, added = line[7:].strip(), None, []
        elif line.startswith("+++ "):
            flush(); added = []
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path:
            added.append(line[1:])
    flush()
    return found


def run_gitleaks(root):
    """Extra coverage if gitleaks is installed. Values come back redacted."""
    exe = shutil.which("gitleaks")
    if not exe:
        return [], False
    with tempfile.TemporaryDirectory() as tmp:
        report = os.path.join(tmp, "r.json")
        mode = "git" if is_git_repo(root) else "dir"
        subprocess.run([exe, mode, root, "--redact", "--no-banner", "--exit-code", "0",
                        "--report-format", "json", "--report-path", report],
                       capture_output=True, check=False)
        try:
            with open(report, encoding="utf-8") as f:
                items = json.load(f) or []
        except (OSError, ValueError):
            return [], True
    out = []
    for it in items:
        commit = (it.get("Commit") or "")[:10]
        out.append({"rule": "gitleaks:" + str(it.get("RuleID")), "what": it.get("Description") or "secret",
                    "path": it.get("File"), "line": it.get("StartLine"),
                    "where": "history (commit %s)" % commit if commit else "files", "match": "(redacted)"})
        if commit and too_big(root, it.get("File")):
            out[-1]["unopened"] = True
    return out, True


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scan a project for things you shouldn't publish.")
    ap.add_argument("path", nargs="?", help="the project folder")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    ap.add_argument("--no-history", action="store_true", help="skip git history")
    ap.add_argument("--no-gitleaks", action="store_true", help="don't use gitleaks even if installed")
    ap.add_argument("--deny", metavar="FILE", help="files you'll leave out of the clean copy (same file as publish.py)")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    lang = words.pick(args.lang)
    asked = ["--lang", lang] if args.lang else []
    if not args.path:
        print(words.say(lang, "scan_no_path", words.run_line("scan.py", "my-project", *asked)), file=sys.stderr)
        return 2
    root = os.path.abspath(os.path.expanduser(args.path))
    if not os.path.isdir(root):
        print(words.say(lang, "no_folder", args.path), file=sys.stderr)
        return 2
    if args.deny and not os.path.isfile(args.deny):
        print(words.say(lang, "no_deny_file", args.deny), file=sys.stderr)
        return 2
    deny = read_patterns(args.deny) if args.deny else []

    ignore = load_ignore(root)
    findings = scan_files(root, ignore)
    if not args.no_history:
        findings += scan_history(root, ignore, findings)
    used_gitleaks = False
    if not args.no_gitleaks:
        extra, used_gitleaks = run_gitleaks(root)
        findings += extra

    for f in findings:
        f["stays_behind"] = stays_behind(f, deny)
    skipped = skipped_files(root, list_files(root), ignore, deny)
    if args.json:
        print(json.dumps({"root": root, "gitleaks": used_gitleaks, "findings": findings,
                          "skipped": skipped}, indent=2, ensure_ascii=False))
    else:
        print(report(findings, history=not args.no_history and is_git_repo(root), lang=lang,
                     deny=deny, skipped=skipped), end="")
        if used_gitleaks:
            print(words.say(lang, "gitleaks_yes"))
        if all(f["stays_behind"] for f in findings):
            denied = ["--deny", words.home(os.path.abspath(args.deny))] if args.deny else []
            print("\n" + words.say(lang, "next_clear",
                                   words.run_line("where.py", words.home(root), *(denied + asked))))
    return 1 if any(not f["stays_behind"] for f in findings) else 0


# Findings a person must act on before anything else. The rest are judgement calls.
URGENT_RULES = MASKED_RULES | {"risky-file"}


def is_urgent(f):
    return f["rule"] in URGENT_RULES or f["rule"].startswith("gitleaks:")


def distinct(findings):
    """One problem, one line: a key can match two rules on the same spot."""
    seen, unique = set(), []
    for f in findings:
        spot = (f["path"], f["line"], f["match"], f["where"])
        if spot not in seen:
            seen.add(spot)
            unique.append(f)
    return unique


def place(f):
    return (f["path"] or "") + (":%d" % f["line"] if f["line"] else "")


def row(f, lang="en"):
    """One finding in columns: what it is, where, and the (masked) value."""
    name = words.cut(words.what(lang, f["what"]), 32)
    shown = f["match"]
    if lang == "ko":
        shown = re.sub(r"…\((\d+) chars\)$", "…(\\1자)", shown)
    old = "  " + words.say(lang, "old_unopened" if f.get("unopened") else "old_version") if f["where"] != "files" else ""
    return "%s %s %s%s" % (words.pad(name, 32), words.pad(place(f), 28), shown, old)


# The mark and color of each group: fix it, look at it, nothing to do.
URGENT_MARK, CHECK_MARK, BEHIND_MARK = ("!", "red"), ("?",), ("✓", "green")
SHOWN_SKIPPED = 20  # names on screen; --json has them all


def summary(urgent, check, behind, lang):
    """The counts at a glance, between two lines like the card's."""
    rule = "  " + words.paint("─" * 38, "dim")
    lines = [rule]
    for items, mark, key in ((urgent, URGENT_MARK, "sum_urgent"), (check, CHECK_MARK, "sum_check"),
                             (behind, BEHIND_MARK, "sum_behind")):
        if items:
            lines.append("  %s %s  %s" % (words.badge(*mark), words.paint("%2d" % len(items), "bold"),
                                          words.say(lang, key)))
    return lines + [rule]


def next_steps(urgent, check, lang):
    """What a person working alone does now. An AI tool follows guides/review.md instead."""
    steps = []
    if urgent:
        places = list(dict.fromkeys(place(f) for f in urgent))
        steps.append(words.say(lang, "next_fix", ", ".join(places[:3]) + (" …" if len(places) > 3 else "")))
    if check:
        steps.append(words.say(lang, "next_look", "%s:%s" % (check[0]["rule"], check[0]["path"])))
    steps.append(words.say(lang, "next_again"))
    return ([words.paint(words.say(lang, "next_head"), "bold")]
            + ["  %d. %s" % (n, s) for n, s in enumerate(steps, 1)] + ["", words.say(lang, "next_ai"), ""])


def skipped_note(skipped, lang):
    """The files too big to open, by name, and what to do about them."""
    if not skipped:
        return []
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    mb = MAX_FILE_BYTES // (1024 * 1024)
    head = say("big_one", mb) if len(skipped) == 1 else say("big_many", len(skipped), mb)
    lines = [words.badge(*CHECK_MARK) + " " + words.paint(head, "bold")]
    lines += ["  " + rel for rel in skipped[:SHOWN_SKIPPED]]
    if len(skipped) > SHOWN_SKIPPED:
        lines.append("  " + say("big_more", len(skipped) - SHOWN_SKIPPED))
    return lines + ["", say("big_what"), say("big_fine", "big-file:" + skipped[0]), ""]


def report(findings, history=True, closing=None, lang="en", deny=(), skipped=()):
    """Plain-words report for people. Rule ids stay at the end of each line for the AI."""
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    looked = say("looked_history" if history else "looked_files")
    if skipped:
        looked = say("looked_but_big", looked)
    unique = distinct(findings)
    behind = [f for f in unique if f.get("stays_behind", stays_behind(f, deny))]
    left = [f for f in unique if f not in behind]
    urgent = [f for f in left if is_urgent(f)]
    check = [f for f in left if not is_urgent(f)]

    lines = []

    paint = words.paint

    def block(title, items, mark, tone):
        if not items:
            return
        lines.append(words.badge(*mark) + " " + paint(title, "bold", *tone))
        for f in items:
            text = "  " + row(f, lang)
            lines.append((paint(text, "dim") if tone == ("dim",) else text) + "  " + paint("[%s]" % f["rule"], "dim"))
        lines.append("")

    if not left:
        lines.append(paint(say("all_clear_behind" if behind else "all_clear", looked), "bold", "green"))
        lines.append("")
    else:
        n = len(left)
        head = say("count_one", looked) if n == 1 else say("count_many", looked, n)
        if behind:
            head += say("count_behind", len(behind))
        lines.append(paint(head, "bold"))
        lines.append("")
        lines.extend(summary(urgent, check, behind, lang) + [""])
        block(say("urgent"), urgent, URGENT_MARK, ("underline",))
        block(say("check"), check, CHECK_MARK, ())
    lines.extend(skipped_note(skipped, lang))
    block(say("behind"), behind, BEHIND_MARK, ("dim",))
    notes = []
    if any(f["where"] != "files" for f in behind):
        notes.append(say("behind_old"))
    if any(f["where"] == "files" for f in behind):
        notes.append(say("behind_files"))
    if any(is_urgent(f) for f in unique):
        notes.append(say("behind_real"))
    if notes:
        lines.extend(notes + [""])
    if not left:
        lines.append(paint(say("nothing_left"), "green"))
    elif closing:
        lines.append(closing)
    else:
        lines.extend(next_steps(urgent, check, lang))
        lines.append(paint(say("which_fine"), "green"))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
