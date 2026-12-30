#!/usr/bin/env python3
"""Where a project stands on the way to sharing, and what comes next.

Beside the flow: finds the person's place in it. (Map: checks/README.md)

    python3 checks/where.py PROJECT [--deny FILE] [--json] [--lang ko]

Without --deny it uses ../PROJECT-leave-out.txt if that's there (the name
guides/review.md suggests).

For coming back later: a new day, or a new chat with your AI tool that
doesn't remember the last one. It looks at the project and the folder next
to it, and says which steps are done:

    check -> license -> clean copy -> online -> say hello

Reads only. Writes nothing, makes no network calls. "Online" means the clean
copy on this computer has been pushed somewhere; it can't see GitHub itself.

Exit codes: 0 = it worked (whatever the steps say), 2 = usage error.
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import card  # noqa: E402
import license as lic  # noqa: E402
import publish  # noqa: E402
import scan  # noqa: E402
import words  # noqa: E402

STEPS = ("check", "license", "copy", "online", "hello")
# The guide an AI tool follows for each step, so it can pick up from there.
GUIDES = {"check": "review.md", "license": "license.md", "copy": "publish.md",
          "online": "publish.md", "hello": "share.md"}


def look_check(root, deny):
    findings = scan.scan_files(root, scan.load_ignore(root))
    findings += scan.scan_history(root, scan.load_ignore(root), findings)
    # One problem, one count: a key can match two rules on the same spot (as in scan.py's report).
    spots = {(f["path"], f["line"], f["match"], f["where"]) for f in findings if not scan.stays_behind(f, deny)}
    return {"state": "todo" if spots else "done", "count": len(spots)}


def look_license(root):
    name = lic.existing_file(root)
    if not name:
        return {"state": "todo", "label": None, "tracked": False}
    tracked = (not scan.is_git_repo(root)
               or bool(publish.git(root, "ls-files", "--error-unmatch", name).returncode == 0))
    return {"state": "done" if tracked else "todo", "label": card.license_name(root), "tracked": tracked}


def find_copy(root):
    """The newest clean copy made from this project, looked for next to it."""
    parent = os.path.dirname(root.rstrip(os.sep)) or root
    best = None
    for manifest in glob.glob(os.path.join(parent, "*.PUBLISH_MANIFEST.txt")):
        source = publish.manifest_source(manifest)
        copy = manifest[:-len(".PUBLISH_MANIFEST.txt")]
        if source and scan.same_path(source, root) and os.path.isdir(copy):
            if best is None or os.path.getmtime(manifest) > os.path.getmtime(best):
                best = manifest
    return (best[:-len(".PUBLISH_MANIFEST.txt")], best) if best else (None, None)


def changed_since(root, when, deny=(), shipped=()):
    """True if a file that would go out was saved (or deleted) after the copy was made.

    Files that never go out, like .env or ones on the leave-out list, don't count.
    A deleted file counts only if it is in the copy (SHIPPED).
    """
    files, _ = publish.candidate_files(root)
    rules = list(publish.DEFAULT_DENY) + [(p, publish.YOURS) for p in deny]
    included, excluded = publish.select(root, files, None, rules, "en")
    gone = words.say("en", "why_missing")
    if any(why == gone and rel in shipped for rel, why in excluded):
        return True
    for rel in included:
        if scan.is_kit_path(rel) or rel == ".unveilignore":
            continue
        try:
            if os.path.getmtime(os.path.join(root, rel)) > when + 1:
                return True
        except OSError:
            return True
    return False


def look_copy(root, deny=()):
    copy, manifest = find_copy(root)
    if not copy:
        return {"state": "todo", "path": None}
    shipped = {f.decode("utf-8", "replace") if isinstance(f, bytes) else f for f in card.shared_files(copy)}
    stale = changed_since(root, os.path.getmtime(manifest), deny, shipped)
    return {"state": "stale" if stale else "done", "path": copy, "files": len(shipped)}


def look_online(copy):
    if not copy or not scan.is_git_repo(copy):
        return {"state": "todo", "linked": False}
    linked = bool(publish.git(copy, "remote").stdout.strip())
    pushed = publish.git(copy, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}").returncode == 0
    return {"state": "done" if pushed else "todo", "linked": linked}


def look(root, deny=()):
    steps = {"check": look_check(root, deny), "license": look_license(root)}
    steps["copy"] = look_copy(root, deny)
    steps["online"] = look_online(steps["copy"].get("path"))
    steps["hello"] = {"state": "todo"}
    if steps["online"]["state"] == "done" and steps["copy"]["state"] == "stale":
        # Already out there: later work on the project is normal, not a step to redo.
        steps["copy"]["state"] = "done"
    # Steps happen in order: a later "done" doesn't skip an earlier one that still needs the person.
    nxt = next((s for s in STEPS if steps[s]["state"] != "done"), "hello")
    name = card.title_and_line(card.find_readme(root))[0] if card.find_readme(root) else None
    return {"project": root, "name": name or os.path.basename(root.rstrip(os.sep)), "steps": steps,
            "next": nxt, "guide": GUIDES[nxt]}


def render(state, lang="en"):
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    paint = words.paint
    steps = state["steps"]
    rows = []
    c = steps["check"]
    rows.append(("check", say("where_check_done") if c["state"] == "done" else
                 say("where_check_one") if c["count"] == 1 else say("where_check_many", c["count"])))
    l_ = steps["license"]
    label = l_["label"] or say("lic_unknown_kind")
    if lang == "ko" and l_["label"]:
        label = label.replace(" license", " 라이선스")
    if l_["state"] == "done":
        rows.append(("license", label))
    elif l_["label"]:
        rows.append(("license", say("where_license_untracked", label)))
    else:
        rows.append(("license", say("where_license_none")))
    cp = steps["copy"]
    if cp["state"] == "todo":
        rows.append(("copy", say("where_copy_none")))
    else:
        files = say("card_files_one" if cp["files"] == 1 else "card_files", cp["files"])
        note = say("where_copy_stale") if cp["state"] == "stale" else words.home(cp["path"])
        rows.append(("copy", "%s · %s" % (files, note)))
    on = steps["online"]
    rows.append(("online", say("where_online_done") if on["state"] == "done" else
                 say("where_online_linked") if on["linked"] else say("where_not_yet")))
    rows.append(("hello", ""))

    lines = [paint(say("where_head", state["name"]), "bold"), ""]
    seen_next = False
    for step, detail in rows:
        st = steps[step]["state"]
        if step == state["next"] and not seen_next:
            mark, tone, seen_next = "→", ("bold", "yellow"), True
        elif st == "done" and not seen_next:
            mark, tone = "✓", ("green",)
        else:
            mark, tone = "-", ("dim",)
        label = words.pad(say("where_step_" + step), 14)
        shown = paint(detail, "dim") if mark == "-" else detail
        lines.append(("  %s %s %s" % (paint(mark, *tone), paint(label, *(tone[:1] if mark != "✓" else ())),
                                      shown)).rstrip())
    lines.append("")
    lines.append(say("where_next_" + state["next"] + ("_stale" if state["next"] == "copy"
                                                      and steps["copy"]["state"] == "stale" else "")))
    if steps["online"]["state"] != "done":
        lines.append(paint(say("nothing_left"), "green"))
    return "\n".join(lines) + "\n"


def default_deny_file(root):
    """The leave-out list review.md suggests, next to the project, if there is one."""
    path = os.path.join(os.path.dirname(root.rstrip(os.sep)),
                        os.path.basename(root.rstrip(os.sep)) + "-leave-out.txt")
    return path if os.path.isfile(path) else None


def main(argv=None):
    ap = argparse.ArgumentParser(description="Where a project stands on the way to sharing, and what's next.")
    ap.add_argument("path", help="the project folder")
    ap.add_argument("--deny", metavar="FILE", help="your leave-out list, the same file scan.py and publish.py use")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)
    lang = words.pick(args.lang)
    root = os.path.abspath(os.path.expanduser(args.path))
    if not os.path.isdir(root):
        print(words.say(lang, "no_folder", args.path), file=sys.stderr)
        return 2
    if args.deny and not os.path.isfile(args.deny):
        print(words.say(lang, "no_deny_file", args.deny), file=sys.stderr)
        return 2
    deny_file = args.deny or default_deny_file(root)
    deny = scan.read_patterns(deny_file) if deny_file else []
    state = look(root, deny)
    if args.json:
        print(json.dumps(state, indent=2, ensure_ascii=False))
    else:
        print(render(state, lang), end="")
    return 0


if __name__ == "__main__":
    words.setup_output()
    words.need_git()
    sys.exit(main())
