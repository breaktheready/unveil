"""What the scripts say to people, in English and Korean.

Under the flow: every script speaks through this. (Map: checks/README.md)

Pick the language with --lang (en or ko), or UNVEIL_LANG. With neither, a
Korean system language (LANG=ko_KR..., or Korean Windows) picks Korean;
anything else is English.
For other languages the AI translates the English output, as the guides say.
"""
import os
import shlex
import shutil
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules  # noqa: E402

LANGS = ("en", "ko")


def pick(lang=None):
    for value in (lang, os.environ.get("UNVEIL_LANG")):
        if value:
            value = value.strip().lower()[:2]
            return value if value in LANGS else "en"
    # On Windows, ask Windows first: Git Bash sets LANG to English by itself,
    # even on a Korean computer. --lang or UNVEIL_LANG still win.
    if sys.platform == "win32" and KOREAN_LANGID in (windows_language(), windows_region_language()):
        return "ko"
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(var)
        if value:
            return "ko" if value.lower().startswith("ko") else "en"
    return "en"


KOREAN_LANGID = 0x12  # the "primary language" part of a Windows language id


def windows_language():
    """The primary language of Windows' display language, or None. Windows has no LANG."""
    try:
        import ctypes
        return ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
    except (ImportError, AttributeError, OSError):
        return None


def windows_region_language():
    """The primary language of Windows' region format (Settings > Time & language), or None.

    Someone in Korea who installed Windows in English usually still sets the
    region to Korean, so this counts too.
    """
    try:
        import ctypes
        return ctypes.windll.kernel32.GetUserDefaultLCID() & 0x3FF
    except (ImportError, AttributeError, OSError):
        return None


def utf8_output():
    """Print in UTF-8 even where the system default can't spell Korean or a "✓".

    On Windows, output that goes to an AI tool rather than a window uses the old
    code page (cp1252 or cp949), so Korean text could crash or turn into "?".
    """
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass


# Color and weight, only for a person reading a real terminal. When an AI tool
# runs the scripts, output goes to a pipe, not a terminal, so it stays plain
# text with no escape codes for the AI to paste into a chat.
COLOR = False
STYLES = {"bold": "1", "dim": "2", "red": "31", "green": "32", "yellow": "33", "cyan": "36", "underline": "4",
          "reverse": "7"}


def wants_color(stream=None):
    """True when the output is a terminal a person is looking at.

    UNVEIL_COLOR=always or never decides outright. NO_COLOR (no-color.org)
    and TERM=dumb turn it off. FORCE_COLOR is ignored on purpose: some AI
    tools set it, and their output must stay plain.
    """
    choice = os.environ.get("UNVEIL_COLOR", "").strip().lower()
    if choice in ("always", "1", "yes"):
        return True
    if choice in ("never", "0", "no") or os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb":
        return False
    stream = stream or sys.stdout
    try:
        if not stream.isatty():
            return False
    except (AttributeError, ValueError, OSError):
        return False
    return windows_ansi() if sys.platform == "win32" else True


def windows_ansi():
    """Ask the Windows console to understand color codes. False if it can't."""
    try:
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)  # the window's output
        mode = ctypes.c_uint32()
        if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        return bool(kernel.SetConsoleMode(handle, mode.value | 0x0004))  # virtual terminal mode
    except (ImportError, AttributeError, OSError):
        return False


def paint(text, *styles):
    """Text with color or weight when COLOR is on, unchanged otherwise."""
    if not COLOR or not text:
        return text
    codes = ";".join(STYLES[s] for s in styles)
    return "\033[%sm%s\033[0m" % (codes, text)


def badge(text, *styles):
    """A short label in a filled box, like " ! ". Without color it's just the label with spaces."""
    return paint(" %s " % text, "bold", "reverse", *styles)


def launcher():
    """The word that starts Python on this kind of computer."""
    if sys.platform != "win32":
        return "python3"
    return "py" if shutil.which("py") else "python"


def kit_script(name):
    """Where one of these scripts is, written the way a person would type it from here."""
    full = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    try:
        rel = os.path.relpath(full)
    except ValueError:  # Windows: Unveil is on another drive
        return full
    # PowerShell doesn't expand ~ in a script's path, so Windows keeps the ../ form.
    return home(full) if rel.startswith("..") and sys.platform != "win32" else rel


def typed(path):
    """A path ready to paste into a terminal, with quotes only when it needs them."""
    path = path.replace(os.sep, "/")
    if sys.platform == "win32":
        return '"%s"' % path if " " in path else path
    if path.startswith("~/"):
        return "~/" + shlex.quote(path[2:])
    return shlex.quote(path)


def run_line(script, *args):
    """A whole command to paste, so nobody has to work out the next one."""
    return " ".join([launcher(), typed(kit_script(script))] + [typed(a) for a in args])


def need_git(argv=None):
    """Stop in plain words when git can't be found, instead of a long Python error.

    Common right after installing git on Windows: a window that was already open
    doesn't see it yet.
    """
    if shutil.which("git"):
        return
    print(say(lang_from(argv), "no_git"), file=sys.stderr)
    sys.exit(2)


def lang_from(argv=None):
    """The language asked for on the command line, before argparse has run."""
    argv = sys.argv[1:] if argv is None else argv
    lang = None
    for i, a in enumerate(argv):
        if a == "--lang" and i + 1 < len(argv):
            lang = argv[i + 1]
        elif a.startswith("--lang="):
            lang = a.split("=", 1)[1]
    return pick(lang)


def calm_interrupt(kind, value, tb):
    """Ctrl+C ends with one calm line, not a Python traceback."""
    if issubclass(kind, KeyboardInterrupt):
        print("\n" + say(lang_from(), "stopped_by_you"), file=sys.stderr)
        return
    sys.__excepthook__(kind, value, tb)


def setup_output():
    """Call once at the start of a script: UTF-8 output, color for a terminal, a calm Ctrl+C."""
    global COLOR
    sys.excepthook = calm_interrupt
    utf8_output()
    COLOR = wants_color(sys.stdout)


def say(lang, key, *args):
    text = WORDS.get(lang, WORDS["en"]).get(key) or WORDS["en"][key]
    return text % args if args else text


def what(lang, desc):
    """A finding's plain-words name ("OpenAI API key") in the chosen language."""
    if lang == "ko":
        return KO_WHAT.get(desc, desc)
    return desc


def home(path):
    """Show a path with ~ for the home folder, so a username doesn't scroll by on screen.

    On Windows the rest of the path is shown with / (~/projects/app), which
    PowerShell, Git Bash and Python all understand.
    """
    h = os.path.expanduser("~").rstrip("/\\")
    if not h or h in ("/", "~"):
        return path
    same = os.path.normcase  # Windows: C:\Users\Mina and c:/users/mina are the same folder
    if same(path) == same(h) or same(path).startswith(same(h + os.sep)):
        rest = path[len(h):]
        return "~" + (rest.replace(os.sep, "/") if os.sep != "/" else rest)
    return path


def line_ending(path):
    """The line ending most lines of a text file use: "\\r\\n" (common on Windows) or "\\n"."""
    try:
        with open(path, "rb") as f:
            head = f.read(65536)
    except OSError:
        return "\n"
    crlf = head.count(b"\r\n")
    return "\r\n" if crlf and crlf * 2 >= head.count(b"\n") else "\n"


def shown_width(text):
    """How many columns text takes on screen, counting wide (Korean) letters as two."""
    return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)


def pad(text, width):
    """Left-align text in a column, counting wide (Korean) letters as two."""
    return text + " " * max(0, width - shown_width(text))


def cut(text, width):
    out, shown = "", 0
    for c in text:
        w = 2 if unicodedata.east_asian_width(c) in ("W", "F") else 1
        if shown + w > width:
            break
        out, shown = out + c, shown + w
    return out


WORDS = {
    "en": {
        # scan.py
        "looked_history": "your files and their past versions",
        "looked_files": "your files",
        "looked_but_big": "%s (all but the big ones named below)",
        "big_one": "Too big for me to open (over %d MB), so I haven't seen what's inside",
        "big_many": "%d files too big for me to open (over %d MB), so I haven't seen what's inside",
        "big_more": "and %d more (--json names them all)",
        "big_what": "Take a look at these yourself before you share: a key or someone's details could be in there.",
        "big_fine": "Fine to share? Add a line like %s to .unveilignore, and I won't bring it up again.",
        "all_clear": "All clear. I looked through %s and found nothing that looks private.",
        "all_clear_behind": "All clear. I looked through %s, and nothing that would go out looks private.",
        "count_one": "I looked through %s. One thing to look at with you.",
        "count_many": "I looked through %s. %d things to look at with you.",
        "count_behind": " %d more stay behind on their own.",
        "urgent": "Please handle these first",
        "check": "Worth a quick look, often harmless",
        "behind": "Staying behind on their own, nothing to do",
        "old_version": "(only in an old version)",
        "old_unopened": "(in an old version; today's file is too big for me to open)",
        "behind_old": "Things only in an old version won't come along: the clean copy starts fresh.",
        "behind_files": "Files like .env, and any you chose to leave out, stay on your computer.",
        "behind_real": "If one of these keys was ever pushed anywhere, turn it off on the site that made it. If it never left your computer, you're fine.",
        "nothing_left": "Nothing has left your computer.",
        "which_fine": "Nothing has left your computer. Tell me which of these are fine.",
        "sum_urgent": "to fix before sharing",
        "sum_check": "worth a quick look",
        "sum_behind": "staying behind on their own",
        "next_head": "What to do next",
        "next_fix": "Take the key or password out of %s.\n"
                    "     The program can read it from an environment variable instead.",
        "next_look": "Look at the ones marked ?. Fine to share? Add a line like %s\n"
                     "     to a file named .unveilignore in the project. Not fine? List the file in leave-out.txt,\n"
                     "     next to the project, and add --deny leave-out.txt from now on.",
        "next_again": "Check again. When it says \"All clear\", you're ready for the clean copy.",
        "next_ai": "Rather not do this by hand? Paste this whole report into your AI coding tool and say\n"
                   "\"help me with these, one at a time\". The key values in it are hidden.",
        "next_clear": "Next: a license, then the clean copy. This shows where you are:\n  %s",
        "scan_no_path": "Which folder should I look at? Put it at the end, like this:\n\n  %s\n\n"
                        "In most terminals you can drag the folder onto the window and its path fills in.\n"
                        "I only read it. Nothing is changed and nothing leaves your computer.",
        "gitleaks_yes": "(Second opinion from gitleaks: yes.)",
        "gitleaks_no": "(Second opinion from gitleaks: not installed, that's fine.)",
        "no_folder": "I couldn't find that folder: %s",
        "no_deny_file": "I couldn't find that leave-out list: %s",
        "stopped_by_you": "Stopped. Nothing has left your computer.",
        "no_git": "I couldn't find git on this computer. Unveil needs it to look through old versions and make\n"
                  "the clean copy. If you just installed it, close this window (or your AI tool) and open it again,\n"
                  "then try once more. Nothing has left your computer.",
        # card.py
        "card_head": "Here's what the world will see.",
        "card_no_line": "(no one-line introduction yet)",
        "card_files_one": "%d file",
        "card_files": "%d files",
        "card_fresh": "fresh history",
        "card_history": "%d saved versions in its history",
        "card_no_license": "no license yet",
        "card_staying": "Staying on your computer: ",
        "card_more": " and %d more",
        "card_need_title": "Your README doesn't have a title and a first sentence yet. That's the first\n"
                           "thing people read. Want help writing one before you go on?",
        "card_need_license": "There's no license yet, so others can look but can't reuse it. Want to add one?",
        "card_last": "Nothing has left your computer. When it feels right, the last step is yours.",
        # publish.py
        "pause": "Let's pause here. Before making the copy, I checked the exact files that would go\n"
                 "out, and a few need your eyes. Nothing was written.\n",
        "pause_close": "Once you've decided, fix what needs fixing, and note the harmless ones in\n"
                       ".unveilignore (see guides/review.md). Then we'll try again.",
        "dry_run": "Dry run: nothing was written.",
        "signed_as": "Signed as: %s <%s>",
        "list_saved": "File list saved to %s",
        "copy_ready": "Your clean copy is ready: %s, with a fresh history, at %s",
        "copy_look": "Take a moment to open it and look around. It's exactly what the world will see.",
        "copy_last": "Nothing was pushed. When it feels right, the last step is yours.",
        "commit_msg": "Initial public release",
        "in_home": "%s, in your home folder",
        "push_ok": "Everything checks out. Nothing was pushed. The steps below are yours to do when it feels right.",
        "push_run": "When you're ready, run these yourself:\n",
        "push_desktop": "When you're ready, in GitHub Desktop (desktop.github.com):\n\n"
                        "  1. Sign in with your GitHub account.\n"
                        "  2. File > Add Local Repository..., and choose the folder\n"
                        "     %s\n"
                        "  3. Press \"Publish repository\". Untick \"Keep this code private\"\n"
                        "     if you want everyone to see it, then press Publish.",
        "pub_title": "Unveil file list",
        "pub_source": "Your project: %s",
        "pub_copy": "Clean copy:   %s",
        "pub_preview": "  (preview only, nothing written)",
        "pub_files": "Files that go into the copy:",
        "pub_left": "Left out:",
        "pub_none": "  (nothing)",
        "pub_summary": "In short:",
        "pub_n_files": "  %s, %s in all",
        "pub_n_left": "  %s left out",
        "pub_untracked_one": "  %s that git doesn't keep track of stays on your computer",
        "pub_untracked": "  %s that git doesn't keep track of stay on your computer",
        "pub_untracked_hint": "  If one of these should go out too, add it with `git add` first.",
        "pub_dirty": "  Some changes aren't saved in git yet. The copy uses the files as they are now.",
        "pub_file_one": "1 file",
        "pub_file_many": "%d files",
        "pub_entry_one": "1 other file or folder",
        "pub_entry_many": "%d other files or folders",
        "why_always": "always left out: %s",
        "why_yours": "on your leave-out list",
        "why_not_allowed": "not on your list of files to share",
        "why_symlink": "a shortcut (link), not followed",
        "why_missing": "git lists it, but it isn't on disk",
        "why_odd": "not a normal file",
        "stop": "I stopped here to keep you safe: %s",
        "stop_one_folder": "--push takes one folder: the clean copy you already made and looked over.",
        "stop_review_first": "read the file list first, then add --i-reviewed-the-file-list.",
        "stop_cred_url": "the GitHub address has a username or password in it. Use the plain address.",
        "stop_not_copy": "%s isn't a copy made by Unveil.",
        "stop_commits": "the copy should have exactly one commit, and it has %d.",
        "stop_changed": "the copy has changes since it was made. Make it again: the same command as before, with --again.",
        "stop_has_remote": "the copy is already linked to an online address.",
        "stop_usage": "Tell me two folders: your project, and where the clean copy goes.",
        "stop_no_folder": "I couldn't find that folder: %s",
        "stop_out_inside": "the clean copy would go inside your project. Pick a folder next to it.",
        "stop_src_inside": "your project is inside the folder for the copy.",
        "stop_not_empty": "%s already has things in it. Pick a new or empty folder.",
        "stop_not_empty_ours": "%s is the clean copy you made earlier. To make it fresh, run the same command with --again.",
        "again_not_ours": "%s doesn't look like a clean copy made from this project, so I left it alone. Pick a new or empty folder.",
        "again_online": "%s is already linked to an online address, so I left it alone. Pick a new folder for a fresh copy.",
        "again_versions": "%s has more saved versions than the one Unveil made, so I left it alone. Pick a new folder for a fresh copy.",
        "copy_replaced": "The copy you made earlier was swapped for this fresh one.",
        "copy_kept_aside": "The copy you made earlier had changes of its own, so I kept it as %s. Nothing in it was lost.",
        "stop_manifest": "the file list has to go outside both your project and the copy.",
        "stop_all_left": "Every file ended up on the leave-out list, so there's nothing to share yet. Nothing was written.",
        "stop_author": "Whose name goes on it? Add --author-name and --author-email. A GitHub noreply\n"
                       "address keeps your real email out of public view (GitHub, Settings, Emails).",
        "stop_broke": "Something went wrong while making the copy, so I stopped. Nothing went online. Details: %s",
        "stop_flag_alone": "--i-reviewed-the-file-list only means something with --push.",
        # share.py
        "share_head": "Your post is ready to go on %s.",
        "share_open": "Open the page below.",
        "share_sign_in": "Sign in on the page if you aren't already.",
        "share_sign_in_again": "Sign in on the page if you aren't already. If the boxes are empty after you sign in, open the same link once more.",
        "share_title_long": "The title is %d characters, and Hacker News allows %d. Let's shorten it first.",
        "share_filled": "The %s are filled in. Read them once, in your own voice.",
        "share_no_prefill": "%s doesn't take a ready-made draft from a link, so we'll paste it.",
        "share_text": "The post text is %s. %s",
        "share_on_clipboard": "on your clipboard",
        "share_in_draft": "in the draft I showed you",
        "share_in_yours": "in the file with what you wrote",
        "share_button": "When it feels right, press \"%s\". That part is yours.",
        "share_nothing": "Nothing has been posted.",
        "share_no_text_file": "I couldn't open the draft file %s. Nothing has been posted.",
        "share_bad_url": "The link should be the project's full web address, starting with https://. I got: %s",
        # practice.py
        "practice_ready": "Your practice project is ready at %s",
        "practice_what": "It's a made-up app called Receipt Buddy, with a few problems hidden on purpose.",
        "practice_fake": "The keys in it are fake, so nothing real is at risk. Have fun finding them.",
        "practice_next": "Now see what's hiding in it:\n  %s",
        # demo.py
        "demo_head": "Unveil, a quick look",
        "demo_intro": "Receipt Buddy is a small made-up app, about to go on GitHub. Its keys are fake.\n"
                      "It was made in a temporary folder that is already cleared away.",
        "demo_before": "BEFORE",
        "demo_before_line": "Shared as it is, all of this would go out too. Findings: %d",
        "demo_fix": "FIX",
        "demo_fix_line": "Picked for you here. In your own project, you decide each one.",
        "demo_fix_key": "The key in %s is now read from an environment variable",
        "demo_fix_notes": "%s stays on your computer",
        "demo_fix_license": "An MIT license tells others they may use it",
        "demo_fix_copy": "A clean copy with a fresh history leaves the old deleted key behind",
        "demo_after": "AFTER",
        "demo_after_line": "The clean copy, checked again, history too. Findings: %d",
        "demo_yours": "Now yours",
        "demo_yours_ai": "Open your AI coding tool in your project and paste this:",
        "demo_prompt": "Install this repository and check my project before I make it public: "
                       "https://github.com/breaktheready/unveil",
        "demo_yours_self": "Or look by yourself, with your own folder at the end. It only reads:",
        "demo_folder": "my-project",
        "demo_broke": "The demo stopped partway. Your own files weren't touched, and nothing has left your computer. Details: %s",
        # show.py
        "show_no_folder": "I couldn't find that folder: %s",
        "show_no_file": "I couldn't open %s.",
        "show_out_inside": "I stopped here to keep you safe: the video files would land inside the clean copy. Pick a folder next to it.",
        "show_odd_path": "That folder name has a quote mark or line break in it, so I can't write a safe script for it. Try a simpler name.",
        "show_no_command": "I couldn't tell how this project is started. Tell me the command you'd type, and I'll use that (--run \"...\").",
        "show_odd_command": "That command has both kinds of quote marks in it, so I can't put it in the script safely. Try a simpler version.",
        "show_tape_exists": "There's already a video script at %s. Add --force to write a new one.",
        "show_tape_ready": "The video script is ready: %s",
        "show_tape_runs": "In the video, it types: %s",
        "show_tape_fake": "It uses made-up values for: %s. Your real ones are never used.",
        "show_tape_next": "It runs in a throwaway copy, so your clean copy stays as it is. Nothing has been recorded yet.",
        "show_check_clear": "The video script looks safe: no keys, no private addresses or paths on screen, nothing that prints your settings. Nothing has been recorded yet.",
        "show_check_found": "I read the video script before recording. %d things to change first:",
        "show_check_close": "Change these, then check again. Nothing has been recorded.",
        "show_risky_shows_env_file": "shows a .env file",
        "show_risky_prints_settings": "prints all your settings, keys too",
        "show_risky_echoes_secret": "prints a secret value",
        "show_risky_ssh_folder": "opens your SSH folder",
        "show_risky_shell_history": "shows your command history",
        "show_risky_git_log": "can show names and emails",
        "show_no_ffmpeg": "I need ffmpeg to pull pictures out of the video, and it isn't installed. You can also just watch it once yourself.",
        "show_bad_video": "I couldn't read %s as a video or picture.",
        "show_frames_saved": "Saved %d still pictures in %s.",
        "show_frames_look": "Look at each one for keys, names, emails, addresses or other tabs. Then watch the whole video once.",
        "show_watch_first": "I stopped here: watch the whole video once first. Then add --i-watched-it.",
        "show_need_video": "Which video? Add --video FILE (a .gif, .mp4 or both).",
        "show_not_copy": "I stopped here to keep you safe: %s isn't a clean copy made by publish.py.",
        "show_not_fresh": "I stopped here to keep you safe: the copy should have one fresh commit, and it has %s. Make the copy again.",
        "show_copy_changed": "I stopped here to keep you safe: the copy has changes in it. Make the copy again first.",
        "show_already_out": "This copy is already connected to GitHub, so I left it alone. You can add the video to the project yourself later.",
        "show_too_big": "%s is over 50 MB. GitHub is slow with files that big. A shorter or smaller version works better.",
        "show_video_inside": "Keep the video outside the copy, for example in the -show folder next to it.",
        "show_exists_in_copy": "The copy already has %s, so I left it alone.",
        "show_git_failed": "Something went wrong while updating the copy, so I stopped. Details: %s",
        "show_added": "Added to the clean copy: %s",
        "show_added_readme": "The README shows it right under the first lines.",
        "show_added_no_readme": "There's no README, so it's only in docs/demo/ for now.",
        "show_added_fresh": "The copy still has one fresh commit. Nothing has left your computer.",
        "show_alt": "A short video of %s at work",
        # license.py
        "lic_no_folder": "I couldn't find that folder: %s",
        "lic_has": "It already has a license: %s (%s).",
        "lic_unknown_kind": "a kind I don't recognize",
        "lic_none": "There's no license yet. Without one, people can look but aren't allowed to use or share it.",
        "lic_declared": "%s says: %s",
        "lic_no_libs": "The project lists libraries, but I couldn't see them installed here, so I couldn't check their licenses. Install them and I'll look again.",
        "lic_libs_free": "I checked %d installed libraries. None of them limits your choice.",
        "lic_strong": "These libraries come under the GPL family, which usually means your project has to be GPL too: %s",
        "lic_gpl2_only": "These are GPL version 2 only, and version 3 doesn't fit with them. This choice needs someone who knows licenses: %s",
        "lic_fits": "Your project's GPL license fits these libraries.",
        "lic_name_unused": "This license text has no line for a name, so I didn't add one. That's normal.",
        "lic_weak": "These libraries have a lighter share-back rule (LGPL, MPL or similar). Usually fine to use, worth a look: %s",
        "lic_not_advice": "This is help with choosing, not legal advice.",
        "lic_need_pick": "Which license? Add --pick mit, apache-2.0 or gpl-3.0.",
        "lic_exists": "There's already a license in %s, so I left it alone. Add --replace if you really want to change it.",
        "lic_need_name": "Whose name goes on it? Add --name \"Your Name\" (or your GitHub name).",
        "lic_written": "Wrote LICENSE: %s.",
        "lic_written_next": "Nothing was committed and nothing has left your computer.",
        # where.py
        "where_head": "Where %s stands",
        "where_step_check": "Check",
        "where_step_license": "License",
        "where_step_copy": "Clean copy",
        "where_step_online": "Online",
        "where_step_hello": "Say hello",
        "where_check_done": "all clear",
        "where_check_one": "1 thing to look at",
        "where_check_many": "%d things to look at",
        "where_license_none": "none yet",
        "where_license_untracked": "%s, but git doesn't keep track of it yet",
        "where_copy_none": "not made yet",
        "where_copy_stale": "made before your latest changes",
        "where_online_done": "pushed from this computer",
        "where_online_linked": "linked to an online address, not pushed yet",
        "where_not_yet": "not yet",
        "where_next_check": "Next: the check. A few things are waiting to be looked at together.",
        "where_next_license": "Next: a license, so others may use what you made. It takes a minute or two.",
        "where_next_copy": "Next: the clean copy, the version of your project the world will see.",
        "where_next_copy_stale": "Next: make the clean copy again. Some files changed after it was made.",
        "where_next_online": "Next: put the copy online. That step is yours, and I'll walk you through it.",
        "where_next_hello": "Next: say hello. Pick a place that suits it, and write the first post together.",
        # prepush.py
        "hook_held_one": "I held this push back. One thing in it needs a look first.",
        "hook_held_many": "I held this push back. %d things in it need a look first.",
        "hook_file": "Keep %s on your computer: git rm --cached %s\n"
                     "     The file stays where it is. Add its name to .gitignore so it isn't picked up again.",
        "hook_was_online": "If one of these keys was ever online, turn it off on the site that made it.",
        "hook_look": "Look at the ones marked ?. Fine to share? Add a line like %s\n"
                     "     to a file named .unveilignore in the project. Not fine? Take it out of the file.",
        "hook_amend": "If you changed a file, put the change into the same commit:\n"
                      "     git add -u, then git commit --amend --no-edit.\n"
                      "     A new commit on top isn't enough: the old one would still go along.",
        "hook_older": "If you changed a file, a new commit on top isn't enough: the older ones go along too.\n"
                      "     Ask your AI: \"Combine my commits that aren't pushed yet, so this isn't in any of them.\"",
        "hook_again": "Push again. I'll look once more by myself.",
        "hook_nothing_sent": "This push sent nothing. What was online before is unchanged.",
        "hook_ok": "Unveil looked at what this push sends and found nothing that looks private.",
        "hook_ok_but_big": "Unveil looked at the rest of what this push sends and found nothing that looks private.",
        "hook_broke": "I couldn't look at this push, so I held it back to be safe. Nothing went online. Details: %s",
        "hook_lost": "Unveil held this push back: its check couldn't start, because Python or the Unveil folder isn't "
                     "where it was. Nothing went online. Ask your AI to set up the Unveil push check again, or to "
                     "take it out by deleting pre-push in this project's .git/hooks folder.",
        "hook_which": "Which project? Put the folder you push from at the end.",
        "hook_no_git": "%s isn't the top folder of a git project, so there's no push to check there. "
                       "Use the folder you push from.",
        "hook_on": "Done. From now on I'll look at every push from this project before it goes out.",
        "hook_what": "If something needs a look, the push stops and I'll say what to fix. Key values stay hidden.",
        "hook_kept": "Your own pre-push hook is still there, unchanged (now named %s). It runs right after my check.",
        "hook_off_how": "Changed your mind? This takes it out:\n  %s",
        "hook_theirs": "This project already has its own pre-push hook, so I changed nothing: %s\n"
                       "To keep it and run both, one after the other:\n  %s",
        "hook_two": "There's already a hook set aside at %s, so I changed nothing. Move that file somewhere else first.",
        "hook_edited": "The Unveil hook was changed by hand, so I left it alone: %s\n"
                       "Open it, keep the lines you added somewhere, delete the file, then try again.",
        "hook_elsewhere": "This project keeps its git hooks in its own place (%s), often set up by a tool like Husky.\n"
                          "I changed nothing. To add the check there, put this line first in its pre-push file:\n\n  %s\n\n"
                          "The line has a folder path from this computer in it. If that file is shared with others,\n"
                          "ask before you add it.",
        "hook_switched_off": "Git hooks are switched off where I'm running, often by the AI tool itself to be safe.\n"
                             "I changed nothing. To add the check, run this in your own terminal:\n  %s",
        "hook_none": "There's no Unveil check on this project's pushes. Nothing to take out.",
        "hook_off": "Taken out. Pushes from this project go straight out again, without my look.",
        "hook_off_back": "Taken out. Your own pre-push hook is back in its place, as it was.",
        "hook_failed": "I couldn't change the project's hook. Details: %s",
        # card.py --badge
        "badge_ready": "0 found. This one earned its badge.",
        "badge_paste": "Paste this line near the top of your README:",
        "badge_saved": "I put the small picture it shows at %s.",
        "badge_add": "So it goes out with the README: git -C %s add %s",
        "badge_plain": "Or paste this one line near the top of your README. There's no file to add; the picture comes\n"
                       "from shields.io, like many README badges:",
        "badge_save_how": "This puts the badge in your project, picture included, so it doesn't lean on another site:\n  %s",
        "badge_then": "Then make the clean copy again with --again, so the badge is in it.",
        "badge_means": "It says you checked with Unveil today. It doesn't promise the project is safe, and it won't\n"
                       "notice later changes.",
        "badge_not_yet": "No badge yet: the check still finds %d in here. Sort those out first, then ask again.",
        "badge_big": "No badge yet: some files were too big for me to open.",
        "badge_nothing": "No badge yet: there are no files in here to check.",
        "badge_taken": "There's already a different file at %s, so I left it alone. Nothing was written.",
    },
    "ko": {
        "looked_history": "파일과 예전 버전까지",
        "looked_files": "파일을",
        "looked_but_big": "아래에 적은 큰 파일만 빼고 %s",
        "big_one": "너무 커서(%dMB 넘음) 열어 보지 못한 파일이에요",
        "big_many": "너무 커서 열어 보지 못한 파일이 %d개 있어요(%dMB 넘음)",
        "big_more": "그 밖에 %d개 더 (--json을 붙이면 다 보여요)",
        "big_what": "키나 누군가의 개인 정보가 들어 있을 수도 있으니, 공개하기 전에 직접 한번 봐 주세요.",
        "big_fine": "공개돼도 괜찮으면 .unveilignore에 %s 처럼 한 줄 적어 주세요. 다음부터는 묻지 않을게요.",
        "all_clear": "다 괜찮아요. %s 살펴봤는데, 개인적인 건 보이지 않았어요.",
        "all_clear_behind": "다 괜찮아요. %s 살펴봤는데, 밖으로 나갈 것 중에 개인적인 건 없어요.",
        "count_one": "%s 살펴봤어요. 함께 볼 것이 하나 있어요.",
        "count_many": "%s 살펴봤어요. 함께 볼 것이 %d개 있어요.",
        "count_behind": " 그 밖에 %d개는 저절로 빠져요.",
        "urgent": "이것부터 함께 정리해요",
        "check": "한 번 볼 만한 것, 대개는 괜찮아요",
        "behind": "저절로 빠지는 것, 따로 할 일은 없어요",
        "old_version": "(예전 버전에만 있어요)",
        "old_unopened": "(예전 버전에 있어요. 지금 파일은 너무 커서 못 열어 봤어요)",
        "behind_old": "예전 버전에만 있는 건 따라가지 않아요. 깨끗한 사본은 새 기록으로 시작해요.",
        "behind_files": ".env 같은 파일과 빼기로 한 파일은 내 컴퓨터에만 남아요.",
        "behind_real": "이 키를 어디에도 올린 적이 없다면 괜찮아요. 올린 적이 있다면, 키를 만든 사이트에서 꺼 두세요.",
        "nothing_left": "아무것도 컴퓨터 밖으로 나가지 않았어요.",
        "which_fine": "아무것도 컴퓨터 밖으로 나가지 않았어요. 어떤 게 괜찮은지 알려 주세요.",
        "sum_urgent": "공개 전에 고칠 것",
        "sum_check": "한 번 볼 만한 것",
        "sum_behind": "저절로 빠지는 것",
        "next_head": "이제 이렇게 하면 돼요",
        "next_fix": "키나 비밀번호를 파일에서 빼 주세요: %s\n"
                    "     프로그램이 환경 변수에서 읽게 바꾸면 돼요.",
        "next_look": "? 표시가 붙은 걸 봐 주세요. 공개돼도 괜찮으면 프로젝트 안의 .unveilignore 파일에\n"
                     "     %s 처럼 한 줄 적어요. 안 괜찮으면 프로젝트 옆에 leave-out.txt를 만들어\n"
                     "     파일 이름을 적고, 다음부터 --deny leave-out.txt를 붙여요.",
        "next_again": "다시 확인해요. \"다 괜찮아요\"가 나오면 깨끗한 사본을 만들 차례예요.",
        "next_ai": "직접 하기 번거로우면, 이 결과를 통째로 AI 코딩 도구에 붙여 넣고\n"
                   "\"하나씩 같이 정리해 줘\"라고 말해 보세요. 키 값은 가려져 있어요.",
        "next_clear": "다음은 라이선스, 그다음은 깨끗한 사본이에요. 어디까지 왔는지는 이렇게 봐요:\n  %s",
        "scan_no_path": "어느 폴더를 볼까요? 이렇게 맨 끝에 폴더를 적어 주세요:\n\n  %s\n\n"
                        "대부분의 터미널에서는 폴더를 창으로 끌어다 놓으면 경로가 저절로 채워져요.\n"
                        "읽기만 해요. 바꾸는 것도, 컴퓨터 밖으로 나가는 것도 없어요.",
        "gitleaks_yes": "(gitleaks로 한 번 더 확인했어요.)",
        "gitleaks_no": "(gitleaks는 설치돼 있지 않아요. 괜찮아요.)",
        "no_folder": "그 폴더를 찾지 못했어요: %s",
        "no_deny_file": "그 빼는 목록 파일을 찾지 못했어요: %s",
        "stopped_by_you": "멈췄어요. 아무것도 컴퓨터 밖으로 나가지 않았어요.",
        "no_git": "이 컴퓨터에서 git을 찾지 못했어요. Unveil은 예전 버전을 살펴보고 깨끗한 사본을 만들 때 git이 필요해요.\n"
                  "방금 설치했다면 이 창(또는 AI 도구)을 닫았다가 다시 열고 한 번 더 해 보세요. 아무것도 컴퓨터 밖으로 나가지 않았어요.",
        "card_head": "공개하면 이렇게 보여요.",
        "card_no_line": "(아직 한 줄 소개가 없어요)",
        "card_files_one": "파일 %d개",
        "card_files": "파일 %d개",
        "card_fresh": "새 기록으로 시작",
        "card_history": "저장된 버전 %d개",
        "card_no_license": "아직 라이선스 없음",
        "card_staying": "내 컴퓨터에 남는 것: ",
        "card_more": " 외 %d개",
        "card_need_title": "README에 아직 제목과 첫 문장이 없어요. 사람들이 가장 먼저 읽는 곳이에요.\n"
                           "넘어가기 전에 같이 써 볼까요?",
        "card_need_license": "아직 라이선스가 없어서, 다른 사람이 볼 수는 있어도 가져다 쓸 수는 없어요. 하나 추가할까요?",
        "card_last": "아무것도 컴퓨터 밖으로 나가지 않았어요. 공개는 마음이 정해졌을 때 직접 하시면 돼요.",
        "pause": "잠깐 멈출게요. 사본을 만들기 전에 실제로 나갈 파일만 다시 살펴봤는데,\n"
                 "같이 볼 게 있어요. 아무것도 만들지 않았어요.\n",
        "pause_close": "정하고 나면, 고칠 건 고치고 괜찮은 건 .unveilignore에 적어 두면 돼요\n"
                       "(guides/review.md 참고). 그다음에 다시 해 봐요.",
        "dry_run": "미리 보기만 했어요. 아무것도 만들지 않았어요.",
        "signed_as": "이름: %s <%s>",
        "list_saved": "파일 목록은 여기 저장했어요: %s",
        "copy_ready": "깨끗한 사본이 준비됐어요. %s, 새 기록으로 시작해요. 위치: %s",
        "copy_look": "잠깐 열어서 둘러보세요. 공개되면 딱 이 모습이에요.",
        "copy_last": "아무것도 올리지 않았어요. 공개는 마음이 정해졌을 때 직접 하시면 돼요.",
        "commit_msg": "처음 공개",
        "in_home": "홈 폴더 안의 %s",
        "push_ok": "모두 확인했어요. 아무것도 올리지 않았어요. 아래 순서는 마음이 정해졌을 때 직접 하시면 돼요.",
        "push_run": "준비되면 아래 명령을 직접 실행해 주세요:\n",
        "push_desktop": "준비되면 GitHub Desktop(desktop.github.com)에서:\n\n"
                        "  1. GitHub 계정으로 로그인해요.\n"
                        "  2. File > Add Local Repository... 를 누르고 이 폴더를 골라요:\n"
                        "     %s\n"
                        "  3. \"Publish repository\"를 눌러요. 모두가 보게 하려면\n"
                        "     \"Keep this code private\" 체크를 끄고 Publish를 눌러요.",
        "pub_title": "Unveil 파일 목록",
        "pub_source": "내 프로젝트: %s",
        "pub_copy": "깨끗한 사본: %s",
        "pub_preview": "  (미리 보기, 아무것도 만들지 않음)",
        "pub_files": "사본에 들어가는 파일:",
        "pub_left": "빠지는 것:",
        "pub_none": "  (없음)",
        "pub_summary": "정리하면:",
        "pub_n_files": "  %s, 모두 %s",
        "pub_n_left": "  %s 빠져요",
        "pub_untracked_one": "  git이 챙기지 않는 %s는 내 컴퓨터에 남아요",
        "pub_untracked": "  git이 챙기지 않는 %s는 내 컴퓨터에 남아요",
        "pub_untracked_hint": "  이 중에 같이 올릴 게 있으면, 먼저 `git add`로 챙겨 주세요.",
        "pub_dirty": "  git에 아직 저장하지 않은 변경이 있어요. 사본은 지금 모습 그대로의 파일을 써요.",
        "pub_file_one": "파일 1개",
        "pub_file_many": "파일 %d개",
        "pub_entry_one": "파일이나 폴더 1개",
        "pub_entry_many": "파일이나 폴더 %d개",
        "why_always": "늘 빼는 것: %s",
        "why_yours": "빼기로 한 목록에 있어요",
        "why_not_allowed": "공유할 목록에 없어요",
        "why_symlink": "바로가기(링크)라 따라가지 않았어요",
        "why_missing": "git 목록엔 있는데 실제 파일이 없어요",
        "why_odd": "일반 파일이 아니에요",
        "stop": "안전하게 여기서 멈췄어요. %s",
        "stop_one_folder": "--push에는 폴더 하나만 알려 주세요. 이미 만들어서 살펴본 깨끗한 사본이요.",
        "stop_review_first": "파일 목록을 먼저 읽고, 그다음에 --i-reviewed-the-file-list를 붙여 주세요.",
        "stop_cred_url": "GitHub 주소 안에 아이디나 비밀번호가 들어 있어요. 기본 주소만 써 주세요.",
        "stop_not_copy": "%s는 Unveil이 만든 사본이 아니에요.",
        "stop_commits": "사본에는 기록이 딱 하나여야 하는데, %d개 있어요.",
        "stop_changed": "사본을 만든 뒤에 바뀐 게 있어요. 전과 같은 명령에 --again을 붙여 다시 만들어 주세요.",
        "stop_has_remote": "사본이 이미 온라인 주소와 연결돼 있어요.",
        "stop_usage": "폴더 두 개를 알려 주세요. 내 프로젝트, 그리고 깨끗한 사본이 생길 곳이요.",
        "stop_no_folder": "그 폴더를 찾지 못했어요: %s",
        "stop_out_inside": "깨끗한 사본이 내 프로젝트 안에 생기게 돼요. 옆에 있는 폴더를 골라 주세요.",
        "stop_src_inside": "내 프로젝트가 사본 폴더 안에 있어요.",
        "stop_not_empty": "%s에 이미 뭔가 들어 있어요. 새 폴더나 빈 폴더를 골라 주세요.",
        "stop_not_empty_ours": "%s는 전에 만든 깨끗한 사본이에요. 새로 만들려면 같은 명령에 --again을 붙여 주세요.",
        "again_not_ours": "%s는 이 프로젝트로 만든 깨끗한 사본이 아닌 것 같아서 그대로 두었어요. 새 폴더나 빈 폴더를 골라 주세요.",
        "again_online": "%s는 이미 온라인 주소와 연결돼 있어서 그대로 두었어요. 새로 만들 사본은 다른 폴더를 골라 주세요.",
        "again_versions": "%s에는 Unveil이 만든 기록 말고도 저장된 버전이 더 있어서 그대로 두었어요. 새로 만들 사본은 다른 폴더를 골라 주세요.",
        "copy_replaced": "전에 만든 사본을 이 새 사본으로 바꿨어요.",
        "copy_kept_aside": "전에 만든 사본에 따로 바뀐 게 있어서 %s로 옮겨 두었어요. 그 안의 내용은 그대로예요.",
        "stop_manifest": "파일 목록은 내 프로젝트와 사본 밖에 저장해야 해요.",
        "stop_all_left": "모든 파일이 빼는 목록에 들어가서, 아직 공유할 게 없어요. 아무것도 만들지 않았어요.",
        "stop_author": "누구 이름으로 올릴까요? --author-name과 --author-email을 붙여 주세요. GitHub의 noreply\n"
                       "주소를 쓰면 진짜 이메일이 공개되지 않아요(GitHub 설정의 Emails 화면에 있어요).",
        "stop_broke": "사본을 만들다 문제가 생겨서 멈췄어요. 온라인에 올라간 건 없어요. 자세한 내용: %s",
        "stop_flag_alone": "--i-reviewed-the-file-list는 --push와 함께일 때만 뜻이 있어요.",
        "share_head": "%s에 올릴 글이 준비됐어요.",
        "share_open": "아래 페이지를 열어 주세요.",
        "share_sign_in": "아직 로그인 전이라면 그 페이지에서 로그인해 주세요.",
        "share_sign_in_again": "아직 로그인 전이라면 그 페이지에서 로그인해 주세요. 로그인한 뒤 칸이 비어 있으면, 같은 링크를 한 번 더 열면 돼요.",
        "share_title_long": "제목이 %d자인데, Hacker News는 %d자까지예요. 먼저 줄여 볼게요.",
        "share_filled": "%s까지 채워 뒀어요. 내 말투인지 한 번 읽어 보세요.",
        "share_no_prefill": "%s는 링크로 초안을 받지 않아서, 직접 붙여 넣을 거예요.",
        "share_text": "글 본문은 %s. %s",
        "share_on_clipboard": "클립보드에 담아 뒀어요",
        "share_in_draft": "보여 드린 초안 그대로예요",
        "share_in_yours": "직접 쓰신 글을 담아 둔 파일에 있어요",
        "share_button": "마음이 정해지면 \"%s\" 버튼을 눌러 주세요. 그 버튼은 직접 누르는 거예요.",
        "share_nothing": "아직 아무것도 올리지 않았어요.",
        "share_no_text_file": "초안 파일 %s을 열지 못했어요. 아직 아무것도 올리지 않았어요.",
        "share_bad_url": "링크는 https://로 시작하는 프로젝트 전체 주소여야 해요. 받은 값: %s",
        "practice_ready": "연습 프로젝트를 만들었어요: %s",
        "practice_what": "Receipt Buddy라는 가짜 앱이에요. 문제 몇 개를 일부러 숨겨 뒀어요.",
        "practice_fake": "안에 든 키는 모두 가짜라 위험한 건 없어요. 즐겁게 찾아보세요.",
        "practice_next": "뭐가 숨어 있는지 볼까요?\n  %s",
        "demo_head": "Unveil 맛보기",
        "demo_intro": "Receipt Buddy라는 작은 가짜 앱을 GitHub에 올리려는 참이에요. 안에 든 키는 다 가짜예요.\n"
                      "임시 폴더에 만들었고, 벌써 깨끗이 치웠어요.",
        "demo_before": "지금 그대로",
        "demo_before_line": "이대로 올리면 이것들도 같이 나가요. 찾은 것: %d개",
        "demo_fix": "정리",
        "demo_fix_line": "여기서는 대신 골랐어요. 내 프로젝트에서는 하나씩 직접 정해요.",
        "demo_fix_key": "%s의 키는 이제 환경 변수에서 읽어요",
        "demo_fix_notes": "%s는 내 컴퓨터에만 남아요",
        "demo_fix_license": "MIT 라이선스를 넣어서 다른 사람도 쓸 수 있어요",
        "demo_fix_copy": "새 기록으로 시작한 깨끗한 사본이라, 예전에 지운 키는 따라가지 않아요",
        "demo_after": "정리한 뒤",
        "demo_after_line": "깨끗한 사본을 기록까지 다시 확인했어요. 찾은 것: %d개",
        "demo_yours": "이제 내 프로젝트 차례예요",
        "demo_yours_ai": "내 프로젝트에서 AI 코딩 도구를 열고, 이 문장을 붙여 넣으세요:",
        "demo_prompt": "이 저장소를 설치해서 내 프로젝트를 공개 전에 살펴봐 줘: "
                       "https://github.com/breaktheready/unveil",
        "demo_yours_self": "직접 보고 싶다면 맨 끝에 내 폴더를 적으면 돼요. 읽기만 해요:",
        "demo_folder": "my-project",
        "demo_broke": "맛보기가 중간에 멈췄어요. 내 파일은 건드리지 않았고, 컴퓨터 밖으로 나간 것도 없어요. 자세한 내용: %s",
        "show_no_folder": "그 폴더를 찾지 못했어요: %s",
        "show_no_file": "%s 파일을 열지 못했어요.",
        "show_out_inside": "안전하게 멈췄어요. 영상 파일이 깨끗한 사본 안에 생기게 돼요. 사본 옆 폴더를 골라 주세요.",
        "show_odd_path": "폴더 이름에 따옴표나 줄바꿈이 있어서 안전한 대본을 쓸 수 없어요. 더 간단한 이름으로 해 볼까요?",
        "show_no_command": "이 프로그램을 어떻게 시작하는지 찾지 못했어요. 평소 입력하는 명령을 알려 주시면 그걸로 할게요(--run \"...\").",
        "show_odd_command": "명령에 두 종류의 따옴표가 다 있어서 대본에 안전하게 넣을 수 없어요. 더 간단하게 바꿔 볼까요?",
        "show_tape_exists": "%s에 영상 대본이 이미 있어요. 새로 쓰려면 --force를 붙여 주세요.",
        "show_tape_ready": "영상 대본을 만들었어요: %s",
        "show_tape_runs": "영상에서 입력할 명령: %s",
        "show_tape_fake": "%s 값은 지어낸 값으로 넣었어요. 진짜 값은 쓰지 않아요.",
        "show_tape_next": "버려도 되는 임시 사본에서 돌아가서, 깨끗한 사본은 그대로예요. 아직 아무것도 녹화하지 않았어요.",
        "show_check_clear": "영상 대본은 안전해 보여요. 화면에 키나 내부 주소, 개인 경로가 나오지 않고, 설정값을 출력하는 명령도 없어요. 아직 아무것도 녹화하지 않았어요.",
        "show_check_found": "녹화 전에 영상 대본을 읽어 봤어요. 먼저 바꿀 것이 %d개 있어요.",
        "show_check_close": "이것만 바꾸고 다시 확인해요. 아직 아무것도 녹화하지 않았어요.",
        "show_risky_shows_env_file": ".env 파일을 화면에 보여 줘요",
        "show_risky_prints_settings": "키까지 포함한 설정값을 전부 출력해요",
        "show_risky_echoes_secret": "비밀값을 출력해요",
        "show_risky_ssh_folder": "SSH 폴더를 열어요",
        "show_risky_shell_history": "명령 기록을 보여 줘요",
        "show_risky_git_log": "이름과 이메일이 보일 수 있어요",
        "show_no_ffmpeg": "영상에서 사진을 뽑으려면 ffmpeg가 필요한데, 설치돼 있지 않아요. 영상을 한 번 직접 봐도 괜찮아요.",
        "show_bad_video": "%s 파일을 영상이나 사진으로 읽지 못했어요.",
        "show_frames_saved": "정지 화면 %d장을 %s에 저장했어요.",
        "show_frames_look": "한 장씩 보면서 키, 이름, 이메일, 주소, 다른 탭이 보이지 않는지 확인해요. 그다음 영상을 처음부터 끝까지 한 번 봐요.",
        "show_watch_first": "여기서 멈췄어요. 먼저 영상을 처음부터 끝까지 한 번 봐 주세요. 그다음 --i-watched-it을 붙여요.",
        "show_need_video": "어떤 영상인가요? --video 파일 을 붙여 주세요(.gif나 .mp4, 둘 다도 돼요).",
        "show_not_copy": "안전하게 멈췄어요. %s는 publish.py로 만든 깨끗한 사본이 아니에요.",
        "show_not_fresh": "안전하게 멈췄어요. 사본에는 새 기록이 하나만 있어야 하는데, %s개가 있어요. 사본을 다시 만들어요.",
        "show_copy_changed": "안전하게 멈췄어요. 사본 안에 바뀐 내용이 있어요. 사본을 먼저 다시 만들어요.",
        "show_already_out": "이 사본은 이미 GitHub과 이어져 있어서 손대지 않았어요. 영상은 나중에 직접 프로젝트에 넣으면 돼요.",
        "show_too_big": "%s 파일이 50MB를 넘어요. GitHub에서 느려지니 더 짧거나 작은 버전이 좋아요.",
        "show_video_inside": "영상은 사본 바깥에 두세요. 예를 들면 사본 옆의 -show 폴더요.",
        "show_exists_in_copy": "사본에 이미 %s가 있어서 손대지 않았어요.",
        "show_git_failed": "사본을 고치다가 문제가 생겨서 멈췄어요. 자세한 내용: %s",
        "show_added": "깨끗한 사본에 넣었어요: %s",
        "show_added_readme": "README 첫 문단 바로 아래에 영상이 보여요.",
        "show_added_no_readme": "README가 없어서 지금은 docs/demo/ 폴더에만 있어요.",
        "show_added_fresh": "사본은 여전히 새 기록 하나예요. 아무것도 밖으로 나가지 않았어요.",
        "show_alt": "%s 짧은 소개 영상",
        "lic_no_folder": "그 폴더를 찾지 못했어요: %s",
        "lic_has": "이미 라이선스가 있어요: %s (%s).",
        "lic_unknown_kind": "제가 모르는 종류",
        "lic_none": "아직 라이선스가 없어요. 없으면 사람들이 구경은 해도 가져다 쓰거나 나눌 수는 없어요.",
        "lic_declared": "%s에는 이렇게 적혀 있어요: %s",
        "lic_no_libs": "프로젝트가 라이브러리를 쓰는데, 여기에 설치된 게 보이지 않아서 라이선스는 확인하지 못했어요. 설치한 뒤에 다시 볼게요.",
        "lic_libs_free": "설치된 라이브러리 %d개를 확인했어요. 고르는 데 걸리는 건 없어요.",
        "lic_strong": "GPL 계열 라이브러리가 있어요. 보통 내 프로젝트도 GPL이어야 해요: %s",
        "lic_gpl2_only": "GPL 2판만 허락하는 라이브러리예요. 3판과는 맞지 않아서, 라이선스를 잘 아는 사람과 정하는 게 좋아요: %s",
        "lic_fits": "내 프로젝트의 GPL 라이선스가 이 라이브러리들과 잘 맞아요.",
        "lic_name_unused": "이 라이선스 문서에는 이름을 넣는 줄이 없어서 이름은 넣지 않았어요. 원래 그래요.",
        "lic_weak": "공유 조건이 가벼운 라이브러리가 있어요(LGPL, MPL 같은 것). 대개 써도 괜찮지만 한 번 볼 만해요: %s",
        "lic_not_advice": "고르는 걸 돕는 안내이고, 법률 조언은 아니에요.",
        "lic_need_pick": "어떤 라이선스로 할까요? --pick mit, apache-2.0, gpl-3.0 중 하나를 붙여 주세요.",
        "lic_exists": "%s에 이미 라이선스가 있어서 손대지 않았어요. 정말 바꾸려면 --replace를 붙여 주세요.",
        "lic_need_name": "누구 이름을 넣을까요? --name \"내 이름\"을 붙여 주세요(GitHub 이름도 괜찮아요).",
        "lic_written": "LICENSE 파일을 만들었어요: %s.",
        "lic_written_next": "아직 커밋하지 않았고, 아무것도 밖으로 나가지 않았어요.",
        "where_head": "%s, 지금 여기까지 왔어요",
        "where_step_check": "확인",
        "where_step_license": "라이선스",
        "where_step_copy": "깨끗한 사본",
        "where_step_online": "온라인",
        "where_step_hello": "알리기",
        "where_check_done": "다 괜찮아요",
        "where_check_one": "함께 볼 것 1개",
        "where_check_many": "함께 볼 것 %d개",
        "where_license_none": "아직 없어요",
        "where_license_untracked": "%s, 그런데 아직 git이 챙기지 않아요",
        "where_copy_none": "아직 안 만들었어요",
        "where_copy_stale": "마지막으로 고치기 전에 만든 사본이에요",
        "where_online_done": "이 컴퓨터에서 올렸어요",
        "where_online_linked": "온라인 주소와 이어졌지만 아직 안 올렸어요",
        "where_not_yet": "아직이에요",
        "where_next_check": "다음은 확인이에요. 함께 볼 것이 기다리고 있어요.",
        "where_next_license": "다음은 라이선스예요. 다른 사람이 가져다 쓸 수 있게 해 줘요. 1~2분이면 돼요.",
        "where_next_copy": "다음은 깨끗한 사본이에요. 공개했을 때 보일 바로 그 모습이에요.",
        "where_next_copy_stale": "다음은 깨끗한 사본을 다시 만드는 거예요. 사본을 만든 뒤에 바뀐 파일이 있어요.",
        "where_next_online": "다음은 온라인에 올리기예요. 이건 직접 하시는 단계고, 하나씩 안내해 드릴게요.",
        "where_next_hello": "다음은 알리기예요. 어울리는 곳을 골라 첫 글을 같이 써요.",
        "hook_held_one": "이번 푸시를 잠깐 멈췄어요. 먼저 볼 것이 하나 있어요.",
        "hook_held_many": "이번 푸시를 잠깐 멈췄어요. 먼저 볼 것이 %d개 있어요.",
        "hook_file": "이 파일은 내 컴퓨터에만 두세요: %s → git rm --cached %s\n"
                     "     파일은 그대로 남아 있어요. 다음에 또 담기지 않게 .gitignore에 이름을 적어 두세요.",
        "hook_was_online": "이 중에 한 번이라도 온라인에 올린 키가 있다면, 키를 만든 사이트에서 꺼 두세요.",
        "hook_look": "? 표시가 붙은 걸 봐 주세요. 공개돼도 괜찮으면 프로젝트 안의 .unveilignore 파일에\n"
                     "     %s 처럼 한 줄 적어요. 안 괜찮으면 파일에서 빼 주세요.",
        "hook_amend": "파일을 고쳤다면 같은 커밋에 담아 주세요:\n"
                      "     git add -u 다음에 git commit --amend --no-edit\n"
                      "     새 커밋을 덧붙이는 걸로는 부족해요. 예전 커밋도 같이 올라가거든요.",
        "hook_older": "파일을 고쳤어도 새 커밋을 덧붙이는 걸로는 부족해요. 예전 커밋도 같이 올라가거든요.\n"
                      "     AI에게 \"아직 안 올린 커밋을 합쳐서, 어디에도 이게 안 남게 해 줘\"라고 말해 보세요.",
        "hook_again": "다시 푸시해요. 그때 제가 알아서 한 번 더 볼게요.",
        "hook_nothing_sent": "이번 푸시로 나간 건 없어요. 전에 올린 것도 그대로예요.",
        "hook_ok": "Unveil이 이번 푸시로 나갈 것을 살펴봤어요. 개인적인 건 보이지 않아요.",
        "hook_ok_but_big": "Unveil이 이번 푸시로 나갈 나머지를 살펴봤어요. 개인적인 건 보이지 않아요.",
        "hook_broke": "이번 푸시를 살펴보지 못해서 안전하게 멈췄어요. 온라인에 올라간 건 없어요. 자세한 내용: %s",
        "hook_lost": "Unveil이 푸시를 멈췄어요. 파이썬이나 Unveil 폴더가 있던 자리에 없어서 확인을 시작하지 못했어요. "
                     "온라인에 올라간 건 없어요. AI에게 \"Unveil 푸시 전 확인을 다시 설정해 줘\"라고 말해 보세요. "
                     "빼고 싶다면 이 프로젝트의 .git/hooks 폴더에서 pre-push를 지우면 돼요.",
        "hook_which": "어느 프로젝트에 걸까요? 맨 끝에 푸시하는 폴더를 적어 주세요.",
        "hook_no_git": "%s는 git 프로젝트의 맨 위 폴더가 아니라서 확인할 푸시가 없어요. 푸시하는 폴더를 알려 주세요.",
        "hook_on": "다 됐어요. 이제 이 프로젝트에서 푸시할 때마다 나가기 전에 제가 먼저 볼게요.",
        "hook_what": "볼 것이 있으면 푸시를 멈추고 무엇을 고칠지 알려 드려요. 키 값은 가려서 보여 줘요.",
        "hook_kept": "원래 있던 pre-push hook은 내용 그대로 있어요(이름만 %s). 제 확인이 끝나면 이어서 돌아가요.",
        "hook_off_how": "마음이 바뀌면 이렇게 빼면 돼요:\n  %s",
        "hook_theirs": "이 프로젝트에는 이미 pre-push hook이 있어서 아무것도 바꾸지 않았어요: %s\n"
                       "그대로 두고 둘 다 차례로 돌리려면:\n  %s",
        "hook_two": "%s에 따로 둔 hook이 이미 있어서 아무것도 바꾸지 않았어요. 그 파일을 먼저 다른 곳으로 옮겨 주세요.",
        "hook_edited": "Unveil hook을 누가 직접 고친 것 같아서 그대로 두었어요: %s\n"
                       "파일을 열어 더한 내용을 다른 곳에 옮겨 두고, 파일을 지운 다음 다시 해 주세요.",
        "hook_elsewhere": "이 프로젝트는 git hook을 따로 정한 곳(%s)에 둬요. 보통 Husky 같은 도구가 이렇게 해요.\n"
                          "아무것도 바꾸지 않았어요. 거기에도 확인을 걸려면 pre-push 파일 맨 앞에 이 줄을 넣어요:\n\n  %s\n\n"
                          "이 줄에는 내 컴퓨터의 폴더 경로가 들어 있어요. 다른 사람과 같이 쓰는 파일이라면\n"
                          "넣기 전에 먼저 물어보세요.",
        "hook_switched_off": "지금 제가 돌아가는 곳에서는 git hook이 꺼져 있어요. AI 도구가 안전을 위해 꺼 두기도 해요.\n"
                             "아무것도 바꾸지 않았어요. 확인을 걸려면 내 터미널에서 직접 실행해 주세요:\n  %s",
        "hook_none": "이 프로젝트의 푸시에는 Unveil 확인이 걸려 있지 않아요. 뺄 것도 없어요.",
        "hook_off": "뺐어요. 이제 이 프로젝트의 푸시는 확인 없이 바로 나가요.",
        "hook_off_back": "뺐어요. 원래 쓰던 pre-push hook도 제자리에 그대로 돌려놨어요.",
        "hook_failed": "프로젝트의 hook을 바꾸지 못했어요. 자세한 내용: %s",
        "badge_ready": "찾은 것 0개. 배지를 달아도 돼요.",
        "badge_paste": "이 한 줄을 README 위쪽에 붙여 넣으세요:",
        "badge_saved": "배지 그림은 여기 넣어 뒀어요: %s",
        "badge_add": "README와 같이 나가도록 담아 두세요: git -C %s add %s",
        "badge_plain": "아니면 이 한 줄만 README 위쪽에 붙여 넣으세요. 더할 파일은 없고, 그림은 다른 README 배지처럼\n"
                       "shields.io에서 와요:",
        "badge_save_how": "배지 그림까지 내 프로젝트 안에 넣어요. 다른 사이트에 기대지 않아도 돼요:\n  %s",
        "badge_then": "그다음 --again으로 깨끗한 사본을 다시 만들면 배지까지 들어가요.",
        "badge_means": "오늘 Unveil로 확인했다는 뜻이에요. 안전하다는 보증은 아니고, 나중에 바뀐 것까지 알지는 못해요.",
        "badge_not_yet": "아직 배지를 드릴 수 없어요. 확인에서 나온 게 %d개 있어요. 정리하고 다시 해 봐요.",
        "badge_big": "아직 배지를 드릴 수 없어요. 너무 커서 열어 보지 못한 파일이 있어요.",
        "badge_nothing": "아직 배지를 드릴 수 없어요. 여기에는 확인할 파일이 없어요.",
        "badge_taken": "%s에 이미 다른 파일이 있어서 그대로 두었어요. 아무것도 쓰지 않았어요.",
    },
}

# Names of what the check finds come from rules.py. These are the few that aren't rules.
KO_WHAT = dict(rules.KO_NAMES)
KO_WHAT.update({
    "git internals": "git 내부 파일",
    "dependencies folder": "라이브러리 폴더",
    "SSH key": "SSH 키",
    "macOS folder metadata": "맥 폴더 정보 파일",
    "kit file (review decisions)": "Unveil 확인 기록",
    "Unveil itself": "Unveil 자체",
    "photo with GPS location": "위치 정보가 담긴 사진",
})
