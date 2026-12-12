#!/usr/bin/env python3
"""Show the preview card for a clean copy: what the world will see.

    python3 card.py <copy> [--manifest PATH] [--json]

Reads only the copy and its manifest. Writes nothing, makes no network calls.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words  # noqa: E402

LICENSES = [
    ("MIT License", "MIT license"), ("Apache License", "Apache 2.0 license"),
    ("GNU GENERAL PUBLIC LICENSE", "GPL license"), ("GNU LESSER", "LGPL license"),
    ("Mozilla Public License", "MPL 2.0 license"), ("BSD", "BSD license"),
    ("Unlicense", "Unlicense"), ("ISC License", "ISC license"),
]


def find_readme(copy):
    for name in sorted(os.listdir(copy)):
        if name.lower() in ("readme.md", "readme.markdown", "readme.txt", "readme"):
            return os.path.join(copy, name)
    return None


def title_and_line(path):
    """Title and first plain sentence of a README.

    The title is the first top-level heading (# Name). READMEs that open with
    a cover image instead (like ours) often say "Name: tagline" in the image's
    alt text, so that's the fallback. Skips HTML, badges, images and code.
    """
    with open(path, encoding="utf-8", errors="replace") as f:
        raw_lines = f.read().splitlines()
    title, line, alt, after = None, None, None, None
    in_code = False
    for i, raw in enumerate(raw_lines):
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if alt is None:
            m = re.search(r'<img[^>]*\balt="([^"]+)"', s) or re.search(r"!\[([^\]]+)\]\(", s)
            if m and ":" in m.group(1) and "badge" not in s:
                alt = m.group(1)
        if re.match(r"#\s", s):
            title, after = s[1:].strip(), i + 1
            break
    if title is None and alt:
        name, _, rest = alt.partition(":")
        return name.strip(), rest.strip()[:1].upper() + rest.strip()[1:] if rest.strip() else None
    if title is None:
        return None, None
    in_code = False
    for raw in raw_lines[after:]:
        s = raw.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not s or s.startswith(("<", "![", "[!", ">", "|", "---", "#")):
            continue
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
        text = re.sub(r"[*_`]", "", text)
        m = re.match(r"(.+?[.!?])(\s|$)", text)
        line = (m.group(1) if m else text)[:140]
        break
    return title, line


def license_name(copy):
    for name in sorted(os.listdir(copy)):
        if name.upper().startswith(("LICENSE", "LICENCE", "COPYING")):
            with open(os.path.join(copy, name), encoding="utf-8", errors="replace") as f:
                head = f.read(400)
            for marker, label in LICENSES:
                if marker.lower() in head.lower():
                    return label
            return "a license"
    return None


# Section headings in every language publish.py writes, old and new.
HEAD_FILES = ("Files to publish:", "Files that go into the copy:", "사본에 들어가는 파일:")
HEAD_LEFT = ("Excluded:", "Left out:", "빠지는 것:")
HEAD_END = ("Summary:", "In short:", "정리하면:")
NOTHING = ("(none)", "(nothing)", "(없음)")


def read_manifest(path):
    """Files published and files left behind, from publish.py's manifest."""
    published, left = [], []
    section = None
    with open(path, encoding="utf-8") as f:
        for raw in f:
            s = raw.rstrip("\n")
            if s in HEAD_FILES + HEAD_LEFT + HEAD_END:
                section = "files" if s in HEAD_FILES else "left" if s in HEAD_LEFT else None
                continue
            if section == "files" and s.strip():
                published.append(s.split(None, 2)[-1])
            elif section == "left" and s.strip() and s.strip() not in NOTHING:
                left.append(s.strip().split("  -- ")[0])
    return published, left


def shared_files(copy):
    """The files the copy will share. That's what git holds, so leftovers from
    running the app in the copy (like __pycache__) don't count."""
    git_dir = os.path.join(copy, ".git")
    if os.path.isdir(git_dir):
        r = subprocess.run(["git", "--git-dir", git_dir, "--work-tree", copy, "ls-files", "-z"],
                           capture_output=True, check=False)
        if r.returncode == 0:
            return [f for f in r.stdout.split(b"\0") if f]
    files = []
    for dirpath, dirnames, filenames in os.walk(copy):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        files += filenames
    return files


def saved_versions(copy):
    """How many commits the folder's git history has, or None if it can't tell.

    A clean copy has exactly one. Someone may run the card on the project
    itself, and then "fresh history" would not be true.
    """
    if not os.path.isdir(os.path.join(copy, ".git")):
        return None
    r = subprocess.run(["git", "-C", copy, "rev-list", "--count", "--all"],
                       capture_output=True, text=True, check=False)
    n = r.stdout.strip()
    return int(n) if r.returncode == 0 and n.isdigit() else None


def build(copy, manifest):
    readme = find_readme(copy)
    title, line = title_and_line(readme) if readme else (None, None)
    files = shared_files(copy)
    left = read_manifest(manifest)[1] if manifest and os.path.isfile(manifest) else []
    return {
        "title": title or os.path.basename(os.path.normpath(copy)),
        "has_title": bool(title),
        "line": line,
        "files": len(files),
        "license": license_name(copy),
        "versions": saved_versions(copy),
        "left_behind": left,
    }


def width(text):
    """How many columns a line takes on screen, counting Korean letters as two."""
    return words.shown_width(text)


def render(card, lang="en"):
    """The card. Between the two lines is what the world will see; below them,
    what stays on your computer. The lines are plain characters, so the card
    reads the same pasted into a chat as it does in a terminal."""
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    paint = words.paint
    lic = card["license"]
    if lic and lang == "ko":
        lic = lic.replace(" license", " 라이선스")
    versions = card.get("versions")
    history = say("card_history", versions) if versions and versions > 1 else say("card_fresh")
    facts = " · ".join([say("card_files_one" if card["files"] == 1 else "card_files", card["files"]), history,
                        lic or say("card_no_license")])
    title, line = card["title"], card["line"] or say("card_no_line")
    # At most 38 long: Korean Windows console fonts draw "─" twice as wide,
    # and 76 columns still fit an 80-column window without wrapping.
    rule = "─" * max(24, min(38, max(width(t) for t in (title, line, facts)) + 2))

    lines = [paint(say("card_head"), "bold"), ""]
    lines.append("  " + paint(rule, "dim"))
    lines.append("  " + paint(title, "bold"))
    lines.append("  " + (paint(line, "bold") if not card["line"] else line))
    lines.append("")
    lines.append("  " + (facts if lic else facts.replace(say("card_no_license"),
                                                         paint(say("card_no_license"), "bold"))))
    lines.append("  " + paint(rule, "dim"))
    if card["left_behind"]:
        shown = card["left_behind"][:5]
        more = len(card["left_behind"]) - len(shown)
        lines.append("  " + paint(say("card_staying") + ", ".join(shown) + (say("card_more", more) if more else ""),
                                  "dim"))
    lines.append("")
    if not card["has_title"] or not card["line"]:
        lines.append(say("card_need_title"))
    if not card["license"]:
        lines.append(say("card_need_license"))
    lines.append(paint(say("card_last"), "green"))
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Show what the world will see, from a clean copy.")
    ap.add_argument("copy", help="the clean copy made by publish.py")
    ap.add_argument("--manifest", metavar="PATH", help="default: <copy>.PUBLISH_MANIFEST.txt next to it")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    copy = os.path.abspath(os.path.expanduser(args.copy))
    if not os.path.isdir(copy):
        print(words.say(words.pick(args.lang), "no_folder", args.copy), file=sys.stderr)
        return 2
    manifest = args.manifest or os.path.normpath(copy) + ".PUBLISH_MANIFEST.txt"
    card = build(copy, manifest)
    print(json.dumps(card, indent=2, ensure_ascii=False) if args.json else render(card, words.pick(args.lang)), end="" if not args.json else "\n")
    return 0


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
