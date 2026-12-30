#!/usr/bin/env python3
"""Help pick a license, and write it once the person has chosen.

In the flow: clean up. (Map: checks/README.md)

    python3 license.py look PROJECT
    python3 license.py write PROJECT --pick mit|apache-2.0|gpl-3.0 [--name "Your Name"] [--year 2026]

look   says whether the project already has a license, what its own settings
       say (package.json, pyproject.toml), and whether any library that's
       already installed in it (node_modules, a virtual environment) comes
       under the GPL family, which can limit the choice.
write  puts the chosen license text in LICENSE. It won't replace a license
       that's already there unless you add --replace. It doesn't commit.

This is help with choosing, not legal advice. Standard library only, no
network: the license texts ship with Unveil in templates/licenses/.
Exit codes: 0 = fine, 1 = something to talk through, 2 = usage problem.
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card  # noqa: E402
import words  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXTS = {
    "mit": ("MIT.txt", "MIT license"),
    "apache-2.0": ("Apache-2.0.txt", "Apache 2.0 license"),
    "gpl-3.0": ("GPL-3.0.txt", "GPL license"),
}
LICENSE_FILES = ("LICENSE", "LICENCE", "COPYING")
STRONG = re.compile(r"(?i)\b(A?GPL|GNU (Affero )?General Public)")
WEAK = re.compile(r"(?i)\b(LGPL|GNU Lesser|MPL|Mozilla Public|EPL|Eclipse Public)")
VENV_DIRS = (".venv", "venv", "env")


def existing_file(project):
    for name in sorted(os.listdir(project)):
        if name.upper().startswith(LICENSE_FILES):
            return name
    return None


def declared(project):
    """License names the project's own settings files mention."""
    found = []
    pkg = os.path.join(project, "package.json")
    if os.path.isfile(pkg):
        try:
            with open(pkg, encoding="utf-8") as f:
                value = json.load(f).get("license")
            if isinstance(value, str) and value.strip():
                found.append(("package.json", value.strip()))
        except (OSError, ValueError, AttributeError):
            pass
    py = os.path.join(project, "pyproject.toml")
    if os.path.isfile(py):
        with open(py, encoding="utf-8", errors="replace") as f:
            for line in f:
                m = re.match(r'\s*license\s*=\s*(?:\{\s*text\s*=\s*)?"([^"]+)"', line)
                if m:
                    found.append(("pyproject.toml", m.group(1)))
                    break
    return found


def node_libraries(project):
    out = []
    root = os.path.join(project, "node_modules")
    for pkg in glob.glob(os.path.join(root, "*", "package.json")) + \
            glob.glob(os.path.join(root, "@*", "*", "package.json")):
        try:
            with open(pkg, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        lic = data.get("license")
        if isinstance(lic, dict):
            lic = lic.get("type")
        if isinstance(lic, str):
            out.append((data.get("name") or os.path.basename(os.path.dirname(pkg)), lic))
    return out


def lock_libraries(project):
    """package-lock.json (npm 7 and later) lists each library's license, even before installing."""
    out = []
    lock = os.path.join(project, "package-lock.json")
    if not os.path.isfile(lock):
        return out
    try:
        with open(lock, encoding="utf-8") as f:
            packages = json.load(f).get("packages") or {}
    except (OSError, ValueError, AttributeError):
        return out
    for where, data in packages.items():
        if not where or not isinstance(data, dict):
            continue
        lic = data.get("license")
        if isinstance(lic, str):
            out.append((where.split("node_modules/")[-1], lic))
    return out


def python_libraries(project):
    out = []
    for venv in VENV_DIRS:
        # lib/python3.x/site-packages on Mac and Linux, Lib/site-packages on Windows.
        metas = glob.glob(os.path.join(project, venv, "lib", "python*", "site-packages", "*.dist-info", "METADATA"))
        metas += glob.glob(os.path.join(project, venv, "Lib", "site-packages", "*.dist-info", "METADATA"))
        for meta in sorted(set(metas)):
            name, lic = None, []
            try:
                with open(meta, encoding="utf-8", errors="replace") as f:
                    for line in f:
                        if not line.strip():
                            break  # headers end at the first blank line
                        if line.startswith("Name:"):
                            name = line[5:].strip()
                        elif line.startswith(("License:", "License-Expression:")):
                            lic.append(line.split(":", 1)[1].strip())
                        elif line.startswith("Classifier: License ::"):
                            lic.append(line.split("::")[-1].strip())
            except OSError:
                continue
            if lic:
                out.append((name or os.path.basename(os.path.dirname(meta)), " / ".join(lic)[:80]))
    return out


GPL2_ONLY = re.compile(r"(?i)\bGPL-?v?2(?:\.0)?(?![.\d]|-or-later|\+| or later)")


def sort_libraries(libs):
    seen, unique = set(), []
    for n, l in libs:
        if n not in seen:
            seen.add(n)
            unique.append((n, l))
    strong = [(n, l) for n, l in unique if STRONG.search(l) and not WEAK.search(l)]
    weak = [(n, l) for n, l in unique if WEAK.search(l)]
    only2 = [(n, l) for n, l in strong if GPL2_ONLY.search(l) and "AGPL" not in l.upper()]
    return unique, strong, weak, only2


# Files that say a project uses libraries from elsewhere.
DEP_FILES = ("package.json", "requirements.txt", "pyproject.toml", "Pipfile", "setup.py", "setup.cfg")


def do_look(args, lang):
    project = os.path.abspath(os.path.expanduser(args.path))
    if not os.path.isdir(project):
        print(words.say(lang, "lic_no_folder", args.path), file=sys.stderr)
        return 2
    say = lambda key, *a: print(words.say(lang, key, *a))  # noqa: E731
    name = existing_file(project)
    if name:
        label = card.license_name(project)
        if lang == "ko" and label:
            label = label.replace(" license", " 라이선스")
        say("lic_has", name, label or words.say(lang, "lic_unknown_kind"))
    else:
        say("lic_none")
    for where, value in declared(project):
        say("lic_declared", where, value)

    libs, strong, weak, only2 = sort_libraries(
        node_libraries(project) + lock_libraries(project) + python_libraries(project))
    if not libs:
        if any(os.path.exists(os.path.join(project, f)) for f in DEP_FILES):
            say("lic_no_libs")
    elif not strong and not weak:
        say("lic_libs_free", len(libs))
    fits = bool(strong) and not only2 and bool(name) and "GPL" in (card.license_name(project) or "")
    if strong:
        say("lic_strong", ", ".join("%s (%s)" % x for x in strong[:5]))
    if only2:
        say("lic_gpl2_only", ", ".join("%s (%s)" % x for x in only2[:5]))
    elif fits:
        say("lic_fits")
    if weak:
        say("lic_weak", ", ".join("%s (%s)" % x for x in weak[:5]))
    say("lic_not_advice")
    return 0 if name and (not strong or fits) else 1


def do_write(args, lang):
    project = os.path.abspath(os.path.expanduser(args.path))
    if not os.path.isdir(project):
        print(words.say(lang, "lic_no_folder", args.path), file=sys.stderr)
        return 2
    if not args.pick:
        print(words.say(lang, "lic_need_pick"), file=sys.stderr)
        return 2
    have = existing_file(project)
    if have and not args.replace:
        print(words.say(lang, "lic_exists", have), file=sys.stderr)
        return 2
    filename, label = TEXTS[args.pick]
    with open(os.path.join(KIT, "templates", "licenses", filename), encoding="utf-8") as f:
        text = f.read()
    if args.pick == "mit":
        if not (args.name and args.name.strip()):
            print(words.say(lang, "lic_need_name"), file=sys.stderr)
            return 2
        year = args.year or datetime.date.today().year
        text = text.replace("[year]", str(year)).replace("[name]", args.name.strip())
    name_unused = args.pick != "mit" and bool(args.name)
    if have and have != "LICENSE":
        os.remove(os.path.join(project, have))
    with open(os.path.join(project, "LICENSE"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if lang == "ko":
        label = label.replace(" license", " 라이선스")
    print(words.paint(words.say(lang, "lic_written", label), "bold", "green"))
    if name_unused:
        print(words.say(lang, "lic_name_unused"))
    print(words.say(lang, "lic_written_next"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Help pick a license, and write it once you've chosen.")
    ap.add_argument("action", choices=["look", "write"])
    ap.add_argument("path", help="the project folder")
    ap.add_argument("--pick", choices=sorted(TEXTS), help="write: which license")
    ap.add_argument("--name", help="write: whose name goes on an MIT license")
    ap.add_argument("--year", type=int, help="write: the year on an MIT license (default: this year)")
    ap.add_argument("--replace", action="store_true", help="write: replace a license that's already there")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    lang = words.pick(args.lang)
    return do_look(args, lang) if args.action == "look" else do_write(args, lang)


if __name__ == "__main__":
    words.setup_output()
    sys.exit(main())
