#!/usr/bin/env python3
"""Help make a short video that shows a project at work. Optional.

    python3 show.py tape COPY [--run "COMMAND"] [--out DIR]
    python3 show.py check FILE...
    python3 show.py frames VIDEO --out DIR [--count 4]
    python3 show.py add COPY --video FILE [--video FILE] --i-watched-it

tape    writes a starter script for VHS (github.com/charmbracelet/vhs) that
        runs the clean copy's command with made-up settings, in a throwaway
        folder, so the copy itself is never changed. The script goes next to
        the copy, never inside it.
check   reads a video script before recording: keys, private addresses and
        paths that would show, and commands that print settings or a .env.
frames  pulls a few still pictures out of a finished video (needs ffmpeg),
        so you and your AI can look for anything private before it's used.
add     puts the video into the clean copy, under the README's first lines,
        and keeps the copy at one fresh commit. Only after you watched it.

Standard library only. No network. Nothing is recorded or shared by itself.
Exit codes: 0 = fine, 1 = something to change first, 2 = usage or setup problem.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402

FAKE_VALUE = "demo-only-not-real"
RUNNERS = ("python3 ", "python ", "py ", "node ", "npm ", "npx ", "pnpm ", "yarn ", "bun ", "deno ",
           "go run", "cargo run", "ruby ", "bash ", "sh ", "./", "uv run", "poetry run")
CODE_EXT = (".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".rb", ".go", ".sh", ".rs")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".unveil"}
ENV_PATTERNS = [
    re.compile(r"""os\.environ(?:\.get)?\s*[\[(]\s*["']([A-Z_][A-Z0-9_]*)["']"""),
    re.compile(r"""os\.getenv\(\s*["']([A-Z_][A-Z0-9_]*)["']"""),
    re.compile(r"""process\.env\.([A-Z_][A-Z0-9_]*)"""),
    re.compile(r"""process\.env\[\s*["']([A-Z_][A-Z0-9_]*)["']"""),
    re.compile(r"""ENV(?:\.fetch\()?\[?\s*["']([A-Z_][A-Z0-9_]*)["']"""),
    re.compile(r"""os\.Getenv\(\s*"([A-Z_][A-Z0-9_]*)"\s*\)"""),
]
MEDIA_EXT = (".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".mov")
PICTURE_EXT = (".gif", ".png", ".jpg", ".jpeg", ".webp")
MAX_MEDIA_BYTES = 50 * 1024 * 1024

# Commands that would put private things on screen. (id, what it does, regex)
# PowerShell and cmd don't care about upper or lower case, so their parts are (?i:...).
RISKY_COMMANDS = [
    ("shows-env-file", "shows a .env file",
     r"\b(cat|less|more|head|tail|bat|open|code|nano|vim?|(?i:type|Get-Content|gc|notepad))\b"
     r"[^|;&]*\.env\b"),
    ("prints-settings", "prints all your settings, keys included",
     r"(^|[;&|]\s*)(printenv|env|export|set|declare\s+-x)\s*($|[;&|])"
     r"|(?i:\b(Get-ChildItem|gci|dir|ls)\s+(-(Path|LiteralPath)\s+)?env:)"),  # PowerShell
    ("echoes-secret", "prints a secret value",
     r"\b(echo|(?i:Write-Host|Write-Output))\b[^|;&]*(\$((?i:env):)?\{?\w*|%\w*)"
     r"(KEY|TOKEN|SECRET|PASS)\w*"),
    ("ssh-folder", "opens your SSH folder",
     r"(~|\$HOME|\$(?i:env:USERPROFILE)|(?i:%USERPROFILE%))[\\/]\.ssh"),
    ("shell-history", "shows your command history", r"(^|[;&|]\s*)history\b"),
    ("git-log", "can show names and email addresses", r"\bgit\s+(log|show|blame|shortlog)\b"),
]
RISKY_COMPILED = [(rid, desc, re.compile(rx)) for rid, desc, rx in RISKY_COMMANDS]


def git(cwd, *args, env=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)


inside = scan.inside


# ---------- tape ----------

def guess_commands(copy):
    """Commands the README shows in `inline code` that look like running the app."""
    readme = card.find_readme(copy)
    if not readme:
        return []
    with open(readme, encoding="utf-8", errors="replace") as f:
        text = f.read()
    found = []
    # Lines inside ``` blocks first (that's where most READMEs put the run command), then `inline code`.
    fenced = [line.strip().lstrip("$ ").strip() for block in re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
              for line in block.splitlines()]
    inline = [m.group(1).strip() for m in re.finditer(r"(?<!`)`([^`\n]+)`(?!`)", text)]
    for cmd in fenced + inline:
        if cmd.startswith(RUNNERS) and "install" not in cmd and cmd not in found:
            found.append(cmd)
    return found[:1]


def env_names(copy):
    names = []
    for top, dirs, files in os.walk(copy):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if not name.endswith(CODE_EXT):
                continue
            path = os.path.join(top, name)
            try:
                if os.path.getsize(path) > scan.MAX_FILE_BYTES:
                    continue
                with open(path, encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                continue
            for rx in ENV_PATTERNS:
                for m in rx.finditer(text):
                    if m.group(1) not in names:
                        names.append(m.group(1))
    return names


def vhs_string(text):
    """Quote text for a VHS Type line, or None if it can't be quoted safely."""
    if "\n" in text:
        return None
    if '"' not in text:
        return '"%s"' % text
    if "`" not in text:
        return "`%s`" % text
    return None


def build_tape(copy, out, commands, envs):
    readme = card.find_readme(copy)
    title, line = card.title_and_line(readme) if readme else (None, None)
    title = title or os.path.basename(os.path.normpath(copy))
    intro = vhs_string("# %s: %s" % (title, line)) if line else None
    exports = " ".join("%s=%s" % (n, FAKE_VALUE) for n in envs)
    setup = "export PS1='$ ' %s&& D=\"$(mktemp -d)\" && cp -R '%s/.' \"$D\" && cd \"$D\" && clear" % (
        exports + " " if exports else "", copy)
    lines = [
        "# A short video of %s, made with Unveil's show step." % title,
        "# Every setting below is made up (%s). Your real keys are never used." % FAKE_VALUE,
        "# It runs in a throwaway copy, so the clean copy stays exactly as it is.",
        "#",
        "# Before recording:  python3 <kit>/checks/show.py check \"%s\"" % os.path.join(out, "demo.tape"),
        "# Record it:         vhs \"%s\"" % os.path.join(out, "demo.tape"),
        "",
        'Output "%s"' % os.path.join(out, "demo.gif"),
        'Output "%s"' % os.path.join(out, "demo.mp4"),
        "",
        'Set Shell "bash"',
        "Set FontSize 18",
        "Set Width 1200",
        "Set Height 480",
        "Set Padding 28",
        'Set Theme "Catppuccin Latte"',
        "Set TypingSpeed 45ms",
        "",
        "# Quiet setup, not in the video.",
        "Hide",
        "Type `%s`" % setup,
        "Enter",
        "Sleep 500ms",
        "Show",
        "",
    ]
    if intro:
        lines += ["Type %s" % intro, "Enter", "Sleep 800ms", ""]
    for cmd in commands:
        lines += ["Type %s" % vhs_string(cmd), "Sleep 500ms", "Enter", "Sleep 4s", ""]
    lines += ["Hide", "Type `cd / && rm -rf \"$D\"`", "Enter", ""]
    return "\n".join(lines)


def do_tape(args, lang):
    copy = os.path.abspath(os.path.expanduser(args.path))
    if not os.path.isdir(copy):
        print(words.say(lang, "show_no_folder", args.path), file=sys.stderr)
        return 2
    out = os.path.abspath(os.path.expanduser(args.out)) if args.out else copy.rstrip(os.sep) + "-show"
    if inside(out, copy):
        print(words.say(lang, "show_out_inside"), file=sys.stderr)
        return 2
    if any(c in copy + out for c in "`'\n"):
        print(words.say(lang, "show_odd_path"), file=sys.stderr)
        return 2
    commands = args.run or guess_commands(copy)
    if not commands:
        print(words.say(lang, "show_no_command"), file=sys.stderr)
        return 2
    if any(vhs_string(c) is None for c in commands):
        print(words.say(lang, "show_odd_command"), file=sys.stderr)
        return 2
    tape_path = os.path.join(out, "demo.tape")
    if os.path.exists(tape_path) and not args.force:
        print(words.say(lang, "show_tape_exists", tape_path), file=sys.stderr)
        return 2
    envs = env_names(copy)
    os.makedirs(out, exist_ok=True)
    with open(tape_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(build_tape(copy, out, commands, envs))
    print(words.say(lang, "show_tape_ready", tape_path))
    print(words.say(lang, "show_tape_runs", ", ".join(commands)))
    if envs:
        print(words.say(lang, "show_tape_fake", ", ".join(envs)))
    print(words.say(lang, "show_tape_next"))
    return 0


# ---------- check ----------

def shown_lines(path, text):
    """(line number, text that ends up on screen or in the program) pairs.

    For a VHS tape that's the text of Type lines while the recording is
    showing. For anything else, every line.
    """
    if not path.endswith(".tape"):
        return list(enumerate(text.splitlines(), 1))
    out, showing = [], True
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if s == "Hide":
            showing = False
        elif s == "Show":
            showing = True
        elif showing and s.startswith("Type"):
            body = s[4:].strip()
            if body.startswith("@"):
                body = body.split(None, 1)[1] if " " in body else ""
            out.append((n, body[1:-1] if len(body) >= 2 and body[0] in "\"`'" else body))
    return out


def check_text(path, text):
    findings = []
    rel = os.path.basename(path)
    # Secrets anywhere: a hidden line can still hand a real key to the program.
    for f in scan.scan_text(text, rel, "files", []):
        if f["rule"] in scan.MASKED_RULES:
            findings.append(f)
    for n, line in shown_lines(path, text):
        for f in scan.scan_text(line, rel, "files", []):
            if f["rule"] not in scan.MASKED_RULES:
                f["line"] = n
                findings.append(f)
        for rid, desc, rx in RISKY_COMPILED:
            m = rx.search(line)
            if m:
                findings.append({"rule": rid, "what": desc, "path": rel, "line": n,
                                 "where": "files", "match": line.strip()[:60], "risky": True})
    return findings


def do_check(args, lang):
    findings = []
    for path in args.paths:
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                findings += check_text(path, f.read())
        except OSError:
            print(words.say(lang, "show_no_file", path), file=sys.stderr)
            return 2
    if not findings:
        print(words.say(lang, "show_check_clear"))
        return 0
    print(words.say(lang, "show_check_found", len(findings)))
    for f in findings:
        if f.get("risky"):
            label = words.say(lang, "show_risky_" + f["rule"].replace("-", "_"))
        else:
            label = words.what(lang, f["what"])
        where = "%s:%d" % (f["path"], f["line"])
        print("  %s %s %s" % (words.pad(label, 34), words.pad(where, 18), f["match"]))
    print(words.say(lang, "show_check_close"))
    return 1


# ---------- frames ----------

def do_frames(args, lang):
    video = args.path
    if not os.path.isfile(video):
        print(words.say(lang, "show_no_file", video), file=sys.stderr)
        return 2
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print(words.say(lang, "show_no_ffmpeg"), file=sys.stderr)
        return 2
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", video], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    try:
        duration = float(r.stdout.strip())
    except ValueError:
        print(words.say(lang, "show_bad_video", video), file=sys.stderr)
        return 2
    os.makedirs(args.out, exist_ok=True)
    count = max(1, min(args.count, 12))
    saved = []
    for i in range(1, count + 1):
        t = duration * i / (count + 1)
        if i == count:
            t = max(0.0, duration - 0.3)
        target = os.path.join(args.out, "frame-%02d.png" % i)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % t, "-i", video,
                        "-frames:v", "1", target], capture_output=True)
        if os.path.exists(target):
            saved.append(target)
    print(words.say(lang, "show_frames_saved", len(saved), args.out))
    print(words.say(lang, "show_frames_look"))
    return 0 if saved else 2


# ---------- add ----------

def snippet(title, picture, video, lang="en"):
    alt = words.say(lang, "show_alt", title.replace('"', ""))
    if picture and video:
        img = '<a href="%s"><img src="%s" alt="%s" width="720"></a>' % (video, picture, alt)
    elif picture:
        img = '<img src="%s" alt="%s" width="720">' % (picture, alt)
    else:
        return "[%s](%s)\n" % (alt, video)
    return '<p align="center">\n  %s\n</p>\n' % img


def insert_after_first_paragraph(text, block):
    lines = text.splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines) if re.match(r"#\s", l.strip())), None)
    if start is None:
        return block + "\n" + text
    i, seen = start + 1, False
    while i < len(lines):
        s = lines[i].strip()
        if s and not s.startswith(("<", "![", "[!", "#")):
            seen = True
        elif seen and not s:
            break
        i += 1
    if i >= len(lines) and lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return "".join(lines[:i]) + "\n" + block + "".join(lines[i:])


def do_add(args, lang):
    copy = os.path.abspath(os.path.expanduser(args.path))
    if not args.i_watched_it:
        print(words.say(lang, "show_watch_first"), file=sys.stderr)
        return 2
    if not args.video:
        print(words.say(lang, "show_need_video"), file=sys.stderr)
        return 2
    if not scan.is_git_repo(copy) or not scan.is_git_top(copy):
        print(words.say(lang, "show_not_copy", copy), file=sys.stderr)
        return 2
    n = git(copy, "rev-list", "--count", "--all").stdout.strip()
    if n != "1":
        print(words.say(lang, "show_not_fresh", n or "0"), file=sys.stderr)
        return 2
    if git(copy, "status", "--porcelain").stdout.strip():
        print(words.say(lang, "show_copy_changed"), file=sys.stderr)
        return 2
    if git(copy, "remote").stdout.strip():
        print(words.say(lang, "show_already_out"), file=sys.stderr)
        return 2
    for v in args.video:
        if not os.path.isfile(v) or not v.lower().endswith(MEDIA_EXT):
            print(words.say(lang, "show_bad_video", v), file=sys.stderr)
            return 2
        if os.path.getsize(v) > MAX_MEDIA_BYTES:
            print(words.say(lang, "show_too_big", v), file=sys.stderr)
            return 2
        if inside(v, copy):
            print(words.say(lang, "show_video_inside"), file=sys.stderr)
            return 2

    rels = []
    for v in args.video:
        rel = "docs/demo/" + os.path.basename(v)
        dst = os.path.join(copy, rel)
        if os.path.exists(dst):
            print(words.say(lang, "show_exists_in_copy", rel), file=sys.stderr)
            return 2
        rels.append(rel)

    for v, rel in zip(args.video, rels):
        dst = os.path.join(copy, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(v, dst)

    readme = card.find_readme(copy)
    readme_note = "show_added_no_readme"
    if readme:
        with open(readme, encoding="utf-8") as f:
            text = f.read()
        ending = words.line_ending(readme)
        if not any(rel in text for rel in rels):
            picture = next((r for r in rels if r.lower().endswith(PICTURE_EXT)), None)
            video = next((r for r in rels if not r.lower().endswith(PICTURE_EXT)), None)
            title = card.title_and_line(readme)[0] or os.path.basename(copy)
            # The picture's description follows the README's own language, not the chat's.
            alt_lang = "ko" if re.search("[\uac00-\ud7a3]", text[:2000]) else "en"
            # Keep the README's own line endings, so only the new lines show as changed.
            with open(readme, "w", encoding="utf-8", newline=ending) as f:
                f.write(insert_after_first_paragraph(text, snippet(title, picture, video, alt_lang)))
        readme_note = "show_added_readme"

    name = git(copy, "log", "-1", "--format=%an").stdout.strip()
    email = git(copy, "log", "-1", "--format=%ae").stdout.strip()
    env = dict(os.environ, GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL=email)
    # Stage only what this step made. --force lets docs/demo/ in even if the
    # project ignores it; leftovers from running the app stay out.
    paths = list(rels)
    if readme:
        paths.append(os.path.relpath(readme, copy).replace(os.sep, "/"))
    steps = [["add", "--force", "--"] + paths,
             ["-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
              "commit", "-q", "--no-verify", "--amend", "--no-edit"]]
    for step in steps:
        r = git(copy, *step, env=env)
        if r.returncode != 0:
            print(words.say(lang, "show_git_failed", r.stderr.strip()), file=sys.stderr)
            return 2

    manifest = copy.rstrip(os.sep) + ".PUBLISH_MANIFEST.txt"
    if os.path.isfile(manifest):
        with open(manifest, "a", encoding="utf-8", newline="\n") as f:
            f.write("\nAdded later by the show step (a short video you watched first):\n")
            for rel in rels:
                f.write("  %s\n" % rel)

    print(words.say(lang, "show_added", ", ".join(rels)))
    print(words.say(lang, readme_note))
    print(words.say(lang, "show_added_fresh"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Make a short video that shows your project at work. Optional.")
    ap.add_argument("action", choices=["tape", "check", "frames", "add"])
    ap.add_argument("paths", nargs="+", help="the clean copy (tape, add), files (check) or a video (frames)")
    ap.add_argument("--run", action="append", metavar="COMMAND",
                    help="what to type in the video (default: the first run command in the README)")
    ap.add_argument("--out", metavar="DIR", help="tape: where the script and video go (default: COPY-show); "
                    "frames: where the pictures go")
    ap.add_argument("--force", action="store_true", help="tape: replace a script that's already there")
    ap.add_argument("--count", type=int, default=4, help="frames: how many pictures (default 4)")
    ap.add_argument("--video", action="append", metavar="FILE", help="add: the gif or mp4 to put in the copy")
    ap.add_argument("--i-watched-it", action="store_true", help="add: you watched the whole video first")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    lang = words.pick(args.lang)
    if args.action != "check":
        if len(args.paths) != 1:
            ap.error("%s takes one path" % args.action)
        args.path = args.paths[0]
    if args.action == "tape":
        return do_tape(args, lang)
    if args.action == "check":
        return do_check(args, lang)
    if args.action == "frames":
        if not args.out:
            ap.error("frames needs --out DIR")
        return do_frames(args, lang)
    return do_add(args, lang)


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
