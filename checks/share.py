#!/usr/bin/env python3
"""Get a post ready on a sharing site, without posting it.

After the flow: saying hello. (Map: checks/README.md)

Builds the site's own "new post" link with the title and link filled in where
the site allows it, can put the post text on the clipboard, and can open the
page in the user's browser. Signing in and pressing the post button are always
left to the person. This script never talks to any site itself.

    python3 share.py --site geeknews --title "Show GN: ..." --url https://github.com/you/thing \
        --text-file draft.txt [--copy] [--open]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
import webbrowser
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan  # noqa: E402
import words  # noqa: E402
from urllib.parse import urlencode

# What each site lets us fill from a link. Checked 2026-12. Keep in step with channels/.
SITES = {
    "hn": {
        "name": "Hacker News",
        "page": "https://news.ycombinator.com/submitlink",
        "params": lambda t, u, x, sub: {"u": u, "t": t},
        "filled": "title and link",
        "filled_ko": "제목과 링크",
        "text_goes": "It goes in as the first comment, right after you submit. Hacker News asks for "
                     "no AI-written text, so make sure the words are yours.",
        "text_goes_ko": "제출한 바로 다음 첫 댓글로 올려요. Hacker News는 AI가 쓴 글을 받지 않으니, "
                        "꼭 직접 쓴 말로 올려 주세요.",
        "button": "submit",
    },
    "reddit": {
        "name": "Reddit",
        "page": None,  # depends on the subreddit
        "params": lambda t, u, x, sub: ({"title": t, "selftext": "true", "text": with_link(x, u)} if x
                                         else {"title": t, "url": u}),
        "filled": "title and, usually, the text",
        "filled_ko": "제목과 (대개는) 본문",
        "text_goes": "If the text box is empty, paste it there.",
        "text_goes_ko": "본문 칸이 비어 있으면 거기 붙여 넣어 주세요.",
        "button": "Post",
    },
    "geeknews": {
        "name": "GeekNews",
        "page": "https://news.hada.io/write",
        "params": lambda t, u, x, sub: {"url": u, "title": t},
        "filled": "title and link",
        "filled_ko": "제목과 링크",
        "text_goes": "Paste it into the text box under the link.",
        "text_goes_ko": "링크 아래 본문 칸에 붙여 넣어 주세요.",
        "button": "등록",
    },
    "producthunt": {
        "name": "Product Hunt",
        "page": "https://www.producthunt.com/posts/new",
        "params": None,
        "filled": None,
        "text_goes": "Product Hunt asks step by step; paste the parts where it asks for them.",
        "text_goes_ko": "Product Hunt는 단계별로 물어봐요. 물어볼 때마다 그 부분을 붙여 넣어 주세요.",
        "button": "Launch (or Schedule)",
    },
    "disquiet": {
        "name": "Disquiet",
        "page": "https://disquiet.io/posts/new",
        "params": None,
        "filled": None,
        "text_goes": "Paste it into the writing box.",
        "text_goes_ko": "글쓰기 칸에 붙여 넣어 주세요.",
        "button": "등록",
    },
}


HN_TITLE_MAX = 80


def with_link(text, url):
    """A text post must still carry the project's link."""
    return text if (not url or url in text) else text.rstrip() + "\n\n" + url


def build_link(site, title="", url="", text="", subreddit=""):
    info = SITES[site]
    page = info["page"]
    if site == "reddit":
        page = ("https://www.reddit.com/r/%s/submit" % subreddit.strip("/").split("/")[-1]
                if subreddit else "https://www.reddit.com/submit")
    if not info["params"]:
        return page
    params = {k: v for k, v in info["params"](title, url, text, subreddit).items() if v}
    return page + ("?" + urlencode(params) if params else "")


# (command, how it wants the text). Mac, Linux (Wayland, then X11), then Windows.
# On Windows itself we skip these and use windows_clipboard() below. clip is the
# fallback: it gets UTF-16 so Korean and emoji survive. clip.exe also works from
# inside WSL.
CLIPBOARD = [
    (["pbcopy"], "utf-8"),
    (["wl-copy"], "utf-8"),
    (["xclip", "-selection", "clipboard"], "utf-8"),
    (["clip"], "utf-16"),
    (["clip.exe"], "utf-16"),
]


def clipboard_bytes(text, how):
    # clip.exe reads UTF-16 without a byte-order mark; with one, the mark ends
    # up on the clipboard and pastes as an invisible first character.
    if how == "utf-16":
        return text.encode("utf-16-le")
    return text.encode("utf-8")


def windows_clipboard(text):
    """Put text on the Windows clipboard through Windows itself, no helper program.

    clip.exe keeps a byte-order mark at the start, which then pastes as an
    invisible character, so on Windows we hand the text over directly.
    """
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    user = ctypes.WinDLL("user32", use_last_error=True)
    kernel.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel.GlobalLock.restype = ctypes.c_void_p
    kernel.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel.GlobalFree.argtypes = [wintypes.HGLOBAL]
    kernel.GlobalFree.restype = wintypes.HGLOBAL
    user.OpenClipboard.argtypes = [wintypes.HWND]
    user.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user.SetClipboardData.restype = wintypes.HANDLE
    data = (text.replace("\r\n", "\n").replace("\n", "\r\n") + "\0").encode("utf-16-le")
    handle = kernel.GlobalAlloc(0x0002, len(data))  # GMEM_MOVEABLE
    if not handle:
        return False
    where = kernel.GlobalLock(handle)
    if not where:
        kernel.GlobalFree(handle)
        return False
    ctypes.memmove(where, data, len(data))
    kernel.GlobalUnlock(handle)
    for _ in range(10):  # another program may be holding the clipboard for a moment
        if user.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        kernel.GlobalFree(handle)
        return False
    try:
        user.EmptyClipboard()
        if not user.SetClipboardData(13, handle):  # CF_UNICODETEXT
            kernel.GlobalFree(handle)
            return False
        return True  # Windows owns the memory now
    finally:
        user.CloseClipboard()


def copy_to_clipboard(text):
    """True if the text is on the clipboard."""
    if sys.platform == "win32":
        try:
            if windows_clipboard(text):
                return True
        except (OSError, AttributeError, ValueError):
            pass
    for cmd, how in CLIPBOARD:
        exe = shutil.which(cmd[0])
        if exe:
            try:
                # xclip and wl-copy stay behind to hold the text. Not reading their
                # output means we don't wait for them to go.
                subprocess.run([exe] + cmd[1:], input=clipboard_bytes(text, how), check=True,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
                return True
            except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
                continue
    return False


def render(site, link, copied, has_text, lang="en", opened=True, title=""):
    info = SITES[site]
    say = lambda key, *a: words.say(lang, key, *a)  # noqa: E731
    ko = lang == "ko"
    steps = [] if opened else [say("share_open")]
    # Some sites (GeekNews) drop the ready-made draft on the way through sign-in.
    steps.append(say("share_sign_in_again" if info["filled"] else "share_sign_in"))
    if info["filled"]:
        steps.append(say("share_filled", info["filled_ko"] if ko else info["filled"]))
    else:
        steps.append(say("share_no_prefill", info["name"]))
    if has_text:
        where = say("share_on_clipboard" if copied else "share_in_yours" if site == "hn" else "share_in_draft")
        steps.append(say("share_text", where, info["text_goes_ko"] if ko else info["text_goes"]))
    steps.append(say("share_button", info["button"]))
    paint = words.paint
    lines = [paint(say("share_head", info["name"]), "bold"), ""]
    lines += ["  %s %s" % (paint("%d." % i, "dim"), s_) for i, s_ in enumerate(steps, 1)]
    lines += ["", "  %s" % paint(link, "underline"), ""]
    if site == "hn" and len(title) > HN_TITLE_MAX:
        lines += [say("share_title_long", len(title), HN_TITLE_MAX), ""]
    lines.append(paint(say("share_nothing"), "green"))
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Get a post ready on a sharing site. Never posts.")
    ap.add_argument("--site", required=True, choices=sorted(SITES))
    ap.add_argument("--title", default="")
    ap.add_argument("--url", default="", help="the project's public link")
    ap.add_argument("--text-file", help="the post text, as a file")
    ap.add_argument("--subreddit", default="", help="for Reddit, e.g. SideProject")
    ap.add_argument("--copy", action="store_true", help="put the post text on the clipboard")
    ap.add_argument("--open", action="store_true", help="open the page in the browser")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--lang", help="en or ko (default: UNVEIL_LANG, then the system language)")
    args = ap.parse_args(argv)

    lang = words.pick(args.lang)
    args.url = args.url.strip()
    if args.url and not re.match(r"[a-z][a-z0-9+.-]*:", args.url, re.I) and re.match(r"[^\s/]+\.[^\s]+$", args.url):
        args.url = "https://" + args.url  # github.com/you/thing, pasted without the start
    if args.url and not re.match(r"https?://[^\s/]+\.[^\s]+$", args.url):
        print(words.say(lang, "share_bad_url", args.url), file=sys.stderr)
        return 2
    text = ""
    if args.text_file:
        try:
            text = scan.read_text(os.path.expanduser(args.text_file)).strip()
        except (OSError, UnicodeDecodeError):
            print(words.say(lang, "share_no_text_file", args.text_file), file=sys.stderr)
            return 2
    link = build_link(args.site, args.title, args.url, text, args.subreddit)
    copied = copy_to_clipboard(text) if (args.copy and text) else False
    opened = webbrowser.open(link) if args.open else False

    if args.json:
        print(json.dumps({"site": args.site, "link": link, "copied": copied, "opened": bool(opened),
                          "title_too_long": args.site == "hn" and len(args.title) > HN_TITLE_MAX},
                         ensure_ascii=False, indent=2))
    else:
        print(render(args.site, link, copied, bool(text), lang, bool(opened), args.title),
              end="")
    return 0


if __name__ == "__main__":
    words.setup_output()
    sys.exit(main())
