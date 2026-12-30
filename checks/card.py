#!/usr/bin/env python3
"""Show the preview card for a clean copy: what the world will see.

In the flow: with --badge, check the copy again, then stamp it. (Map: checks/README.md)

    python3 card.py <copy> [--manifest PATH] [--json]
    python3 card.py <copy> --badge [--save PROJECT]

Reads only the copy and its manifest. Writes nothing, makes no network calls.

--badge checks the copy once more, old versions too. Only when nothing at all is
left does it give the README line for an "Unveiled" badge. With --save it also
puts the badge's small picture in PROJECT, at docs/unveiled.svg.
Exit codes with --badge: 0 = here's your badge, 1 = not yet, 2 = usage error.
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publish  # noqa: E402
import scan  # noqa: E402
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


HOME_PAGE = "https://github.com/breaktheready/unveil"
BADGE_FILE = "docs/unveiled.svg"
BADGE_PICTURE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "unveiled.svg")
SHIELDS_PICTURE = "https://img.shields.io/badge/Unveiled-%E2%9C%93-brightgreen"


def badge_line(picture):
    """The README line: the badge, leading to Unveil when someone clicks it."""
    return "[![Unveiled \u2713](%s)](%s)" % (picture, HOME_PAGE)


def look_again(copy, manifest):
    """(files, findings, files too big to open) for exactly what the copy shares.

    Stricter than scan.py: files like .env and things only in old versions count
    here, because the badge speaks for everything people can see. What the person
    already called fine in the project's .unveilignore stays fine; that list
    isn't in the copy itself.
    """
    source = publish.manifest_source(manifest)
    ignore = scan.load_ignore(copy) + (scan.load_ignore(source) if source else [])
    files = [os.fsdecode(f).replace(os.sep, "/") for f in shared_files(copy)]
    findings = scan.scan_paths(copy, files, ignore)
    findings += scan.scan_history(copy, ignore, findings)
    skipped = [f for f in files if scan.too_big(copy, f) and not scan.ignored(ignore, "big-file", f)]
    return files, scan.distinct(findings), skipped


def badge(copy, manifest, save, lang, asked):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    files, findings, skipped = look_again(copy, manifest)
    if findings or skipped or not files:
        print(say("badge_not_yet", len(findings)) if findings else say("badge_big" if skipped else "badge_nothing"))
        print("")
        for f in findings:
            print("  " + scan.row(f, lang))
        if findings:
            print("")
        for line in scan.skipped_note(skipped, lang):
            print(line)
        return 1
    source = publish.manifest_source(manifest)
    # Once the copy is online it is the project; before that, the copy gets made again from the original.
    fresh = bool(source) and os.path.isdir(source) and not publish.git(copy, "remote").stdout.strip()
    if save:
        path = os.path.join(save, *BADGE_FILE.split("/"))
        with open(BADGE_PICTURE, encoding="utf-8") as f:
            picture = f.read()
        if os.path.lexists(path):
            same = False
            if os.path.isfile(path):
                with open(path, encoding="utf-8", errors="replace") as f:
                    same = f.read() == picture
            if not same:
                print(say("badge_taken", words.home(path)), file=sys.stderr)
                return 2
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(picture)
    print(words.paint(say("badge_ready"), "bold", "green"))
    if save:
        print("\n%s\n\n  %s\n" % (say("badge_paste"), badge_line(BADGE_FILE)))
        print(say("badge_saved", words.home(path)))
        print(say("badge_add", words.typed(words.home(save)), BADGE_FILE))
    else:
        print("\n" + say("badge_save_how", words.run_line("card.py", words.home(copy), "--badge", "--save",
                                                          words.home(source if fresh else copy), *asked)))
        print("\n%s\n\n  %s\n" % (say("badge_plain"), badge_line(SHIELDS_PICTURE)))
    if fresh:
        print(say("badge_then"))
    print("\n" + words.paint(say("badge_means"), "dim"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Show what the world will see, from a clean copy.")
    ap.add_argument("copy", help="the clean copy made by publish.py")
    ap.add_argument("--manifest", metavar="PATH", help="default: <copy>.PUBLISH_MANIFEST.txt next to it")
    ap.add_argument("--badge", action="store_true", help="give the README line for an Unveiled badge, if the "
                    "copy checks out with 0 findings")
    ap.add_argument("--save", metavar="PROJECT", help="with --badge: put the badge's picture in this project")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    copy = os.path.abspath(os.path.expanduser(args.copy))
    if not os.path.isdir(copy):
        print(words.say(words.pick(args.lang), "no_folder", args.copy), file=sys.stderr)
        return 2
    manifest = args.manifest or os.path.normpath(copy) + ".PUBLISH_MANIFEST.txt"
    lang = words.pick(args.lang)
    if args.badge:
        save = os.path.abspath(os.path.expanduser(args.save)) if args.save else None
        if save and not os.path.isdir(save):
            print(words.say(lang, "no_folder", args.save), file=sys.stderr)
            return 2
        return badge(copy, manifest, save, lang, ["--lang", lang] if args.lang else [])
    card = build(copy, manifest)
    if args.json:
        print(json.dumps(card, indent=2, ensure_ascii=False))
    else:
        print(render(card, lang), end="")
    return 0


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
