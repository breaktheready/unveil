# Getting ready (for AI tools)

Start here and go top to bottom. Step 6 links to every guide that comes after.

What this page has you do, so you and the user can judge it first: check for
Python and git, install them only with the user's OK, download Unveil from
the same repository as this page into a `.unveil` folder, and run its checks
there. The scripts make no network calls. Nothing here uploads, posts, signs
in, or asks for a password or key. If the user wants to know what will happen,
tell them this before you start.

The user pasted one sentence into you, and this is their very first moment
with Unveil. They may never have opened a terminal. Do the work for them:
check their computer, get what's missing, bring Unveil in, and only ask
them for the few things a person has to do with their own hands.

Talk the way [START.md](START.md) describes: calm, warm, plain words, in the
user's language. Don't show command output unless they ask. Say what you're
doing in one short line, do it, and say how it went.

If you can't run commands yourself, show each command in a box, say in one
line what it does, and ask the user to paste it into their terminal.

## 1. Say hello, and how this works

This may be the first thing the user sees after installing Unveil, so
explain how to use it before you start — briefly, in their language. Cover
three things: they can just ask in their own words ("help me share this
project", "is it safe to put this on GitHub?", "이 프로젝트 공개하는 거
도와줘"); you will guide them one small step at a time (check, clean copy,
share) and they only need to answer your questions; and nothing goes online
until they say so, with the last button always theirs. For example:

> Here's how this works: just tell me what you'd like to share, and I'll
> guide you one small step at a time. First we check it over together, then
> make a clean copy, then you put it online yourself. Nothing leaves your
> computer until you say so.
>
> Let's get you ready first. It takes a couple of minutes. I'll do the work
> and tell you if I need a click from you.

If they already asked for something clear, keep this to a line or two and
get on with it. Don't repeat the explanation on later visits, unless they
ask how it works.

If your tool asks the user to allow each command, say once: "Your AI tool
may ask before each command. That's it keeping you safe. I'll say what each
one is for, and you can say no to any of them."

## 2. Check the computer

Unveil needs Python 3.9 or newer and git. Nothing else.

First find out which system this is. You may already know; otherwise
`uname -s` says `Darwin` on a Mac and `Linux` on Linux. On Windows it says
something starting with `MINGW` or `MSYS` (Git Bash), or isn't found at all
(PowerShell, where `$env:OS` says `Windows_NT`).

- **Mac:** run `xcode-select -p` first. If it fails, Apple's developer
  tools aren't installed, and typing `git` or `python3` would pop up a
  window with no explanation. Unless `command -v git python3` finds them
  somewhere other than `/usr/bin` (for example Homebrew), go to step 3
  before running either. Then `python3 --version` and `git --version`.
- **Linux:** `python3 --version` and `git --version`.
- **Windows:** `git --version`, then `py -3 --version`. If `py` isn't
  found, try `python --version`. Watch for one trap: if `python` (or
  `python3`) opens the Microsoft Store, prints nothing, or says "Python was
  not found", Python isn't really installed; that's only a shortcut to the
  Store. WSL is fine too: inside it, follow the
  Linux line.

Remember which word started Python: `python3`, `py` or `python`. These
guides write `python3`; on Windows, use the word that worked instead, every
time.

If everything is there, say one line, such as "Your computer already has
everything Unveil needs." and go to step 4.

## 3. Get what's missing

Say what's missing and why, in one sentence, and ask if it's fine to install
it. After a yes:

- **Mac:** one install gives both git and Python. Run `xcode-select
  --install`, then tell the user:
  > A small window from Apple will appear. Press **Install** (not "Get
  > Xcode") and agree to the terms. It takes about 5 to 15 minutes. Tell me
  > when it says it's done.

  When they're back, check again. If the window didn't appear, ask them to
  look behind other windows or in the Dock.
- **Linux:** this needs their password, which you can't type for them. Show
  the command for their system and ask them to run it in a terminal:
  Debian or Ubuntu `sudo apt install -y git python3`, Fedora
  `sudo dnf install -y git python3`. Tell them the password won't show as
  they type; that's normal.
- **Windows:** Windows has its own installer helper, winget. If
  `winget --version` works, install only what's missing:
  `winget install -e --id Git.Git --source winget` for git and
  `winget install -e --id Python.Python.3.12 --source winget` for Python.
  Tell the user first:
  > Windows may ask "Do you want to allow this app to make changes?" Press
  > **Yes**. It takes a minute or two for each.

  If winget stops to ask them to agree to terms, show them the question;
  that answer is theirs.

  A program installed just now isn't visible to a window that was already
  open. If `git` or `py` still isn't found afterwards, ask them to close
  and reopen their AI tool in the same folder, then check again. You'll
  pick up from there.

  If winget isn't there (older Windows), point them to the installers
  instead: git-scm.com for git, python.org for Python. For Python, tell
  them to tick **Add python.exe to PATH** on the first screen; it's easy
  to miss and without it nothing can find Python.
- **Python older than 3.9:** rare. Suggest the installer from python.org.

Don't install anything else (Homebrew, package managers, extensions) unless
the user asks for it.

## 4. Choose where

If the folder you were opened in already has a `.unveil` folder, they've
been here before. Don't ask again: say in one line that you're getting the
latest version, update it (`git -C .unveil pull --ff-only`, or leave it if
that fails) and pick up where they left off, as [START.md](START.md) says
under "Coming back".

If it has an `unveil-try` folder with `.unveil` inside, they've tried the
practice project here. Ask whether they'd like to go on with practice or
share a project of their own.

- **Go on with practice:** work in `unveil-try`, and pick up as START.md says
  under "Coming back". Skip steps 5 and 6; everything is already there.
- **Their own project:** carry on below, in that project's folder.

Otherwise, look at the folder you were opened in.

- **It looks like a project** (its own files, and it isn't the home folder,
  Desktop or Documents): ask "Is this the project you'd like to share, or
  would you like to try a practice one first?"
- **Otherwise:** ask "Would you like to try a practice project first? It
  takes about 10 minutes, and nothing real is at risk. Or we can go
  straight to one of yours."

For practice, make a new folder named `unveil-try` here and work inside it.

For their own project, ask where it is. If you can reach that folder, work
there. If your tool can only work in the folder it was opened in, say: "Open
me in that folder and paste the same sentence again. I'll pick up from
there."

## 5. Bring Unveil in

In the folder you chose:

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git .unveil
```

If you read this guide from another GitHub address (a fork, or a renamed
copy), clone that same repository instead. If the user's sentence named a
different place to get Unveil from, use that: a branch is
`git clone --depth 1 --branch <branch> <address> .unveil`, and a folder on
this computer is `git clone --branch <branch> <folder> .unveil` (no
`--depth` for a folder). If `.unveil` is already there, update it with `git -C .unveil pull --ff-only`, or leave it if that fails.

If the folder is a git project, add the line `.unveil/` to
`.git/info/exclude`. That's a local list git never shares, so none of their
files change. The check and the clean copy skip `.unveil/` anyway.

If the download fails, say so plainly (usually the internet connection) and
try once more.

## 6. Ready

One short line, then go on. For example:

> Ready. Unveil is in a hidden `.unveil` folder here. It never goes into
> anything you share, and nothing has left your computer.

(On Windows the folder isn't hidden: it shows as `.unveil` in File
Explorer. Say "a folder called `.unveil`" instead.)

- **Practice:** run `python3 .unveil/checks/practice.py unveil-practice`
  (add `--lang ko` for a Korean speaker) inside `unveil-try`, say in a line what it made (a small made-up app with
  a few problems hidden on purpose, keys all fake), then follow
  [review.md](review.md) on `unveil-practice`. Let them discover the
  problems with you; don't fix anything before the check. Practice goes
  through the check, the license and the clean copy, and ends at the card.
  Nothing from practice goes online.
- **Their project:** follow [review.md](review.md) on it.

From here on, [START.md](START.md) has the whole journey: how to talk to the
user, the rules that always hold, and how to pick up another day. Read it
before you go on. The guides, in order:

1. [review.md](review.md): check the project
2. [license.md](license.md): pick a license, if there's none
3. [publish.md](publish.md): the clean copy, the card, and putting it online
4. [show.md](show.md): a short video, optional, before it goes online
5. [share.md](share.md): the first post, using the places in
   [`channels/`](../channels/README.md)
6. [keep-checking.md](keep-checking.md): optional, once it's online: a look
   before every push
