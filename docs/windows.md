**English** · [한국어](windows.ko.md)

# Unveil on Windows

You're on Windows and you'd like to share something you made. Unveil works
here the same way it does on a Mac: you paste one sentence into your AI
tool, and it walks you through the rest. You don't need WSL, and you don't
need to learn the terminal.

<p align="center">
  <img src="demo/windows-howto.gif" alt="A Windows PowerShell window: checking the computer, the practice project, the check, the fixes, the license, the clean copy, the card and the share page, with captions in Korean and English" width="100%">
</p>

This video was recorded on a Windows computer in GitHub's cloud. The steps
in it are the ones your AI runs for you. Each one has a caption in Korean
and English.

## Get started

1. Open your AI coding tool (Claude Code, Codex or similar) in a folder.
   If it asks which terminal to use, PowerShell is fine.
2. Paste this:

   > Help me get started with Unveil. Read
   > github.com/breaktheready/unveil/blob/main/guides/SETUP.md and follow it.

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

<details>
<summary>Prefer to run it yourself?</summary>

In PowerShell:

```powershell
git clone https://github.com/breaktheready/unveil.git
py unveil/checks/practice.py ~/unveil-practice
py unveil/checks/scan.py ~/unveil-practice
```

Add `--lang ko` for Korean. On Korean Windows it picks Korean by itself.
</details>

## What doesn't work yet

- The short terminal video in the optional show step uses a recorder made
  for Mac and Linux. On Windows, record the screen yourself instead: the
  Snipping Tool can (**Windows-Shift-R** on recent versions).
- The video above was made on a Windows server in the cloud, not a home PC.
  Winget's questions on a brand-new computer, and Korean Windows set up from
  scratch, haven't been tried by a person yet. If something feels off, please
  [tell us](https://github.com/breaktheready/unveil/issues).
