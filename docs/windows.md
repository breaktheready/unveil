**English** · [한국어](windows.ko.md)

# Unveil on Windows

For people on Windows who'd like to share something they made. Unveil works
here the same way it does on a Mac: you paste one sentence into your AI
tool, and it walks you through the rest. You don't need WSL, and you don't
need to learn the terminal.

Every step below runs on a real Windows computer in GitHub's cloud, with
fake keys, each time a change to the kit is proposed. The one thing it
can't watch there is the posting page opening in your browser.

## What it looks like

<a href="demo/windows/windows-howto.mp4"><img src="demo/windows/windows-howto.gif" alt="A Windows console with captions in Korean and English: checking the computer, the practice project, the check finding a masked key, fixing it, picking a license, the clean copy, the card, GitHub Desktop steps and the post text" width="100%"></a>

This two-minute recording is Unveil's own scripts running on a Windows
computer in GitHub's cloud, with the practice project's fake keys. In real use
your AI runs the same steps and you see them in its chat. Captions are in
Korean and English. In the Korean font Windows uses here, `\` shows as `₩`;
it's the same character. The [video file](demo/windows/windows-howto.mp4)
is sharper if the picture is hard to read. It was recorded with an earlier
version: the steps are the same, but the check's screen looks a little
different now.

Here's what your AI does with you, in order. You mostly read and answer.

1. **Check the computer.** It looks for git and Python, and installs them if
   they're missing.
2. **Practice first.** It makes a small made-up app with a few problems
   hidden on purpose. The keys in it are fake.
3. **Look for private things.** It finds the hidden key, a home network
   address and a folder path with a username. Keys show only their first
   few letters.
4. **Fix them together.** It moves the key out of the code and cleans the
   notes, then checks again until it's clear.
5. **Pick a license.** It explains the choices in plain words. You decide.
6. **Make a clean copy.** A new folder with only the files you meant to
   share, and a fresh history. `.env` and old backups stay behind.
7. **See the card.** A short preview of what the world will see.
8. **Get a post ready.** It opens the posting page with the title filled in
   and puts your text on the clipboard. You press the button yourself.

## Get started

1. Open your AI coding tool (Claude Code, Codex or similar) in a folder.
   If it asks which terminal to use, PowerShell is fine, and so is
   Git Bash.
2. Paste this:

   ```text
   Install this repository and check my project before I make it public: https://github.com/breaktheready/unveil
   ```

3. If your computer doesn't have git or Python yet, your AI installs them.
   Windows asks "Do you want to allow this app to make changes?" once or
   twice. Press **Yes**. If it then can't find them, close your AI tool,
   open it again in the same folder, and paste the same sentence.

Then it offers a practice project first, with fake keys only. Nothing goes
online unless you put it there yourself.

## What's different on Windows

- Python starts with `py` instead of `python3`. Your AI knows this.
- The `.unveil` folder isn't hidden in File Explorer. It's still never part
  of what you share.
- If `python` opens the Microsoft Store, Python isn't really installed yet.
  That's a shortcut, not Python. Your AI will install the real one.
- To put the project online, [GitHub Desktop](https://desktop.github.com)
  is the easiest way on Windows too.

Prefer to run it yourself? [Run it yourself](run-it-yourself.md) has every
command. They work in PowerShell too: type `py` instead of `python3`.

## What doesn't work yet

- The short terminal video in the optional show step uses a recorder made
  for Mac and Linux. On Windows, record the screen yourself instead: the
  Snipping Tool can (**Windows-Shift-R** on recent versions).
- These checks run on Windows servers in the cloud, not a home PC. They
  cover a computer with no git or Python yet (installed with winget) and one
  with its region set to Korean. Three things haven't been tried by a person:
  the Windows window that asks "Do you want to allow this app to make
  changes?" during an install, the terms winget asks you to accept the very
  first time on a new PC, and Windows installed in Korean from the start (the
  cloud server can switch its region, but not its display language). If
  something feels off, please
  [tell us](https://github.com/breaktheready/unveil/issues).
- The optional [check before every push](how-it-works.md#a-check-before-every-push)
  is made to work here: it runs in the small shell that comes with Git for
  Windows, so there's nothing more to install. Its automatic tests make real
  pushes to a folder on the same computer. No person has tried it on a home PC
  yet, or with GitHub Desktop.
- WSL should work too, but no one has tried it yet.
