<p align="center">
  <a href="./README.md"><img alt="English" src="https://img.shields.io/badge/English-d9d9d9"></a>
  <a href="./README.ko.md"><img alt="한국어" src="https://img.shields.io/badge/한국어-d9d9d9"></a>
</p>

<p align="center">
  <img src="docs/img/cover.svg" alt="Unveil: never shared your work before? Your AI walks you through it" width="100%">
</p>

**Share what you made, without sharing your keys or your name by accident.**

<a href="docs/demo/film-en.svg"><img src="docs/demo/film-en.svg" alt="A 26-second film. Someone hesitates at the Publish button. Unveil finds six things in a made-up app, they get sorted out one by one, and the next check says zero. It ends with the sentence to paste." width="100%"></a>

**It's for you if** you built something with an AI coding tool and have never
made a project public. Unveil looks it over with you before it goes on GitHub,
then makes a clean copy that's fit to share.

**Start:** open Claude Code, Codex or a similar AI coding tool in your project, and paste this:

```text
Install this repository and check my project before I make it public: https://github.com/breaktheready/unveil
```

AI: read [guides/SETUP.md](guides/SETUP.md) first and follow it exactly.

**From 6 to 0.** Our made-up practice app would have gone out with six things
in it. The clean copy has none. Three of the changes:

| Shared as it is: 6 found | With Unveil: 0 found |
| --- | --- |
| ⚠️ An OpenAI key sits in `src/config.py` | The key moves out of the code |
| ⚠️ A deleted AWS key is still in the old versions | The copy starts with a fresh history |
| `notes.md` shows a home server and a username | It stays on your computer |

- **Runs on your computer.** The checks read your files right where they are.
- **No network.** The checks never go online, and there's no tracking.
- **Keys stay hidden.** Reports show `sk-p…(44 chars)`, never the whole key.
  (Your AI tool still reads your files [the way it always does](#what-it-wont-do).)

**Only want a look?** This runs the example above for real, in about a minute, and touches none of your files:

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
python3 unveil/checks/demo.py
```

<sub>It needs git and Python. On Windows, type `py` instead of `python3`.</sub>

<p align="center">
  <a href="#see-it-in-30-seconds">See it in 30 seconds</a> ·
  <a href="#how-it-feels">How it feels</a> ·
  <a href="#get-started">Get started</a> ·
  <a href="#what-it-wont-do">What it won't do</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<p align="center">
  <a href="https://github.com/breaktheready/unveil/actions/workflows/test.yml"><img alt="Tests" src="https://github.com/breaktheready/unveil/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Works on Mac, Windows and Linux" src="https://img.shields.io/badge/works%20on-Mac%20%C2%B7%20Windows%20%C2%B7%20Linux-informational">
  <img alt="No tracking, checks run on your computer" src="https://img.shields.io/badge/tracking-none-brightgreen">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="Status: early" src="https://img.shields.io/badge/status-early-orange">
</p>

## See it in 30 seconds

1. **Before.** A small made-up app is about to go online. Unveil finds six
   things in it, two of them easy to miss: a key in the code, and one that was
   deleted long ago.
2. **Fix.** The key leaves the code. Private notes stay home. A license goes in.
3. **After.** The clean copy is checked again. Nothing found.
4. **Yours.** You get the sentence to paste for your own project.

This is what `demo.py` prints. In a terminal it's in color.

<!-- real output: demo -->
```text
Unveil, a quick look
Receipt Buddy is a small made-up app, about to go on GitHub. Its keys are fake.
It was made in a temporary folder that is already cleared away.

 BEFORE  Shared as it is, all of this would go out too. Findings: 6

  ! OpenAI API key                   .env:1                       sk-p…(44 chars)
  ! OpenAI API key                   src/config.py:2              sk-p…(44 chars)
  ! AWS access key                   aws.txt                      AKIA…(20 chars)  (only in an old version)
  ! environment file                 .env                         .env
  ? private network address          notes.md:3                   192.168.0.12
  ? folder path with your username   notes.md:4                   /Users/mina/

 FIX  Picked for you here. In your own project, you decide each one.

  ✓ The key in src/config.py is now read from an environment variable
  ✓ notes.md stays on your computer
  ✓ An MIT license tells others they may use it
  ✓ A clean copy with a fresh history leaves the old deleted key behind

 AFTER  The clean copy, checked again, history too. Findings: 0

Here's what the world will see.

  ──────────────────────────────────────
  Receipt Buddy
  Turns a folder of receipts into a tidy monthly summary.

  4 files · fresh history · MIT license
  ──────────────────────────────────────
  Staying on your computer: .env, notes.md

Nothing has left your computer. When it feels right, the last step is yours.

Now yours

  Open your AI coding tool in your project and paste this:
  Install this repository and check my project before I make it public: https://github.com/breaktheready/unveil

  Or look by yourself, with your own folder at the end. It only reads:
  python3 unveil/checks/scan.py my-project
```

<details>
<summary>Watch it in a terminal</summary>

<a href="docs/demo/quick-en.svg"><img src="docs/demo/quick-en.svg" alt="A terminal: six findings before, the fixes, nothing found after, the card, and the sentence to paste" width="100%"></a>
</details>

## Why the first time is hard

<p align="center">
  <a href="docs/demo/story/story-en.mp4"><img src="docs/demo/story/story-en.gif" alt="A 37-second story: sharing for the first time, a calm walk-through with your AI, the card, and the last step left to you" width="640"></a>
  <br><sub>37 seconds. Click for the version with sound.</sub>
</p>

You built something. Maybe over a few weekends, maybe with an AI doing half
the typing. It works, and you'd like other people to see it.

Then the questions start. Is there a password somewhere in there? My name, my
company's name? What do I even write on the page? Where do people share
things like this, and how do I not look silly?

None of this is hard once you've done it. The first time, though, it's a
pile of new words at once, and the easy choice is to not share at all.

Unveil walks you through the whole thing with the AI coding tool you already
use, one small step at a time. The safety check comes first, because
everything else waits on it. You talk the way you normally would. It checks,
it explains, and it asks before anything goes public.

Under the hood it's small: a few Python scripts (standard library only, no
network calls) that scan your files and git history and make a clean copy,
plus plain-text guides your AI tool follows. It never pushes or posts.

## How it feels

You paste the sentence from the top of this page into the AI tool you already
use. After a short setup, it goes something like this (an example conversation):

> **AI:** I looked through everything, old versions too. Three things to
> look at before this goes public.
>
> 1. ⚠️ There's an OpenAI key in `src/config.py`. I can move it out of the
>    code. If it was ever online, please also turn it off on the OpenAI site;
>    deleting it here isn't enough then.
> 2. An AWS key was deleted a while ago, but it's still in the project's
>    history. The public copy will start with a clean history, so it won't
>    come along.
> 3. `notes.md` mentions a home server address. Probably fine, but is it?
>
> Nothing has been uploaded. Tell me which of these are fine and I'll go on.

You answer in your own words. When everything is settled, it makes a clean
copy and shows you what the world will see: the small card near the end of the
[output above](#see-it-in-30-seconds), with your project's name on it.

You put it online yourself. Then it helps you say hello: one or two places
that suit your project, and a first draft in that place's style. (Hacker News
asks for no AI-written text, so there it asks you questions and you write.)
It opens that site's "new post" page, with the title and link filled in
where the site allows it. You sign in, read it once more, and press the
button yourself.

That's the whole idea. You don't need to learn git, licenses or security
words first. Unveil does the remembering; you make the calls. It doesn't
have to happen in one sitting: come back another day, paste the same
sentence, and it picks up where you left off.

## Three steps, at your pace

**1. Check** Looks for keys, passwords, phone numbers, private network
addresses and home folder paths, in your files and their old versions, plus
location data in JPEG photos. Then your AI reads the files for what only a person would notice, like
a customer's name. No license yet? It asks one or two plain
questions and suggests one.

**2. Clean copy** Makes a separate copy with only the files you picked and a
fresh history, then shows you the card above. Your project's own files only
change when you say yes to a fix. Nothing goes online until you say so, and you press the last button.

If you like, it also offers a short video of your project at work before it
goes online, made with made-up values. You watch it first. Saying no is fine.
It needs a small recording tool called VHS; your AI tells you if it's missing.

**3. Share** Suggests where your project would land well (Show HN, Reddit,
Product Hunt, GeekNews, Disquiet), helps you with the first post in that
place's style, tells you the local rules, and opens the page to post on. You
press the button yourself.

## Get started

Open an AI coding tool that can run commands on your computer, such as
Claude Code or Codex, and paste this:

```text
Install this repository and check my project before I make it public: https://github.com/breaktheready/unveil
```

That's all you do. Your AI checks your computer, gets anything that's
missing, and brings Unveil in. If it needs you, it says so in plain words:
on a Mac without Apple's developer tools, that's one **Install** button in a
small window, about 10 minutes. On Windows without Python or git, it's a
**Yes** or two while Windows installs them ([more on Windows](docs/windows.md)).
Your tool may ask before each command; that's it keeping you safe.

### Or install it as a skill, once

If your AI tool uses skills (Claude Code, Codex, Cursor and others do) and you
have Node.js, run this once in a terminal:

```sh
npx skills add breaktheready/unveil -g
```

That's the install done. From then on, just talk to your AI the way you
normally would. Open it in your project folder and say one of these:

- "Help me share this project."
- "Is it safe to put this on GitHub?"
- "Check this before I make it public."

Your AI will explain how it works, then guide you one small step at a time:
check, clean copy, share. You only answer its questions. Nothing goes
online until you say so, and the last button is always yours.

No Node.js, or your tool doesn't use skills? The sentence above does the
same thing, with nothing to install.

Curious what your AI will do before you paste? It follows a page of
plain text, [guides/SETUP.md](guides/SETUP.md): it checks for Python and git,
gets them with your OK if they're missing, and copies Unveil into a `.unveil`
folder in your project. It doesn't push or post anything.

Then it offers a practice project first: a small made-up app with a few
problems hidden on purpose. The keys in it are fake. Go all the way to the
card. Nothing goes online unless you push it yourself.

<details>
<summary>See it on Windows (2 minutes)</summary>

Unveil's scripts running on a Windows computer in GitHub's cloud, with the
practice project's fake keys and captions in Korean and English. With your AI,
you see the same steps in its chat.

<a href="docs/demo/windows/windows-howto.mp4"><img src="docs/demo/windows/windows-howto.gif" alt="A Windows console with captions: checking the computer, the practice project, a masked key found and fixed, a license, the clean copy, the card and the post text" width="100%"></a>

<sub>Recorded with an earlier version. The steps are the same; the check's screen looks a little different now.</sub>

More in [Unveil on Windows](docs/windows.md).
</details>

When you're ready for your own project, open your AI tool in that folder and
paste the same sentence.

**What you need:** an AI coding tool that can open a folder on your computer
and run commands (a chat-only AI in the browser won't work yet), a Mac,
Windows or Linux computer, and a free GitHub account for the moment you put
it online.

<details>
<summary>Prefer to run it yourself?</summary>

The whole journey in a terminal, about a minute, with the practice project:

<img src="docs/demo/demo.svg" alt="A terminal: the check finds a key, then All clear, the clean copy, the card, where you left off, and the share page" width="100%">

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
python3 unveil/checks/practice.py ~/unveil-practice
python3 unveil/checks/scan.py ~/unveil-practice
```

On Windows, type `py` instead of `python3`. The rest is the same in
PowerShell.

<!-- real output: scan -->
```text
I looked through your files and their past versions. 3 things to look at with you. 3 more stay behind on their own.

  ──────────────────────────────────────
   !   1  to fix before sharing
   ?   2  worth a quick look
   ✓   3  staying behind on their own
  ──────────────────────────────────────

 !  Please handle these first
  OpenAI API key                   src/config.py:2              sk-p…(44 chars)  [openai-key]

 ?  Worth a quick look, often harmless
  private network address          notes.md:3                   192.168.0.12  [private-ip]
  folder path with your username   notes.md:4                   /Users/mina/  [home-path]

 ✓  Staying behind on their own, nothing to do
  environment file                 .env                         .env  [risky-file]
  OpenAI API key                   .env:1                       sk-p…(44 chars)  [openai-key]
  AWS access key                   aws.txt                      AKIA…(20 chars)  (only in an old version)  [aws-access-key]

Things only in an old version won't come along: the clean copy starts fresh.
Files like .env, and any you chose to leave out, stay on your computer.
If one of these keys was ever pushed anywhere, turn it off on the site that made it. If it never left your computer, you're fine.

What to do next
  1. Take the key or password out of src/config.py:2.
     The program can read it from an environment variable instead.
  2. Look at the ones marked ?. Fine to share? Add a line like private-ip:notes.md
     to a file named .unveilignore in the project. Not fine? List the file in leave-out.txt,
     next to the project, and add --deny leave-out.txt from now on.
  3. Check again. When it says "All clear", you're ready for the clean copy.

Rather not do this by hand? Paste this whole report into your AI coding tool and say
"help me with these, one at a time". The key values in it are hidden.

Nothing has left your computer. Tell me which of these are fine.
```

Key values are masked, so the report is safe to paste into an AI chat.
Other findings, like an address or a folder path, are shown in full so you
can find them.
Exit code is `0` when nothing needs you and `1` when something does.
Things that stay behind on their own, like `.env` or keys only in an old
version, don't count. Files over 2 MB aren't opened; the report names them so
you can look yourself, and they don't change the exit code. `--deny FILE` marks files you chose to leave out. `--lang ko` shows the
screens in Korean (they also follow the system language). `--json`
gives machine-readable output, `--no-history` skips old commits. In a
terminal, headings and the lines that matter are in color; `NO_COLOR=1`
turns that off. When an AI tool runs the scripts, it usually gets plain
text; if color codes still show up there, `NO_COLOR=1` works there too. If
[gitleaks](https://github.com/gitleaks/gitleaks) is installed, the scanner
uses it too.

To go on to the card, first fix the key in `src/config.py` the way you
would in your own project (for example, read it from an environment
variable). Then, keeping `notes.md` at home and picking MIT:

```sh
echo notes.md > leave-out.txt
python3 unveil/checks/license.py write ~/unveil-practice --pick mit --name Mina
git -C ~/unveil-practice add LICENSE
python3 unveil/checks/publish.py ~/unveil-practice ~/receipt-buddy --deny leave-out.txt --author-name Mina --author-email mina@users.noreply.github.com
python3 unveil/checks/card.py ~/receipt-buddy
```

`publish.py` checks again before it copies, and stops if the key is still
there. `~/receipt-buddy` is the clean copy; nothing is pushed.

The other scripts are `checks/demo.py` (the quick look at the top),
`checks/show.py` (the optional short video),
`checks/share.py` (the post page) and `checks/where.py` (where you left
off, for coming back another day). The step-by-step instructions the AI follows are
in [`guides/`](guides/), and the places to share are in
[`channels/`](channels/).
</details>

## Doesn't GitHub already check for keys?

Partly, and you should keep that on. When you upload to a public project,
GitHub [stops many known kinds of keys](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
at the door.

Unveil looks earlier, while everything is still on your computer, and it looks
for things that aren't keys: your name in a folder path, a phone number, a
customer in the sample data, notes that were only meant for you. Then it helps
with the parts no scanner does: the license, the page, the first hello.

If you put projects online all the time, you probably don't need it. It's for
the first time.

## What it won't do

- **Post for you.** Not now, not later. Communities can tell, and it's your
  name on it.
- **Promise it caught everything.** The built-in rules know the common key
  formats. Treat it as a careful second pair of eyes, not the only one.
- **Phone home.** No tracking, no usage data. The checks run on your machine.
  Unveil's reports hide key values, but your AI tool still reads your files
  the way it always does, so it may see a key when it opens the file.
- **Record the terminal video on Windows.** The optional short video of a
  command line tool uses a Mac and Linux recorder. On Windows you record the
  screen yourself instead (the Snipping Tool can). Everything else runs on
  Windows, in PowerShell or Git Bash. WSL should work too, but no one has
  tried it yet. The whole journey runs on a
  Windows server in GitHub's cloud with every proposed change, but no one has
  tried it on a home PC yet. If something feels off there, please tell us.

## Why it exists

The person who started this builds things quickly and had never once made
one public. It wasn't the code that was hard. It was the whole unfamiliar
process: what might leak, which license, how to put it online, where to say
hello. If that sounds familiar, this is for
you.

## Contributing

Got stuck somewhere, or something felt confusing? That's the most useful
thing you can tell us. [Tell us where you got stuck](https://github.com/breaktheready/unveil/issues/new?template=stuck.yml),
in your own words. No code needed.

Also welcome: a case the check misses, or a guide for a
place to share that you know well. You don't need to write code for the
second one. See [CONTRIBUTING.md](CONTRIBUTING.md).

Found a security problem? Please don't open a public issue. See
[SECURITY.md](SECURITY.md).

## License

MIT
