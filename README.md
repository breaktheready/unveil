<p align="center">
  <a href="./README.md"><img alt="English" src="https://img.shields.io/badge/English-d9d9d9"></a>
  <a href="./README.ko.md"><img alt="한국어" src="https://img.shields.io/badge/한국어-d9d9d9"></a>
</p>

<p align="center">
  <img src="docs/img/cover.svg" alt="Unveil: never shared your work before? Your AI walks you through it" width="100%">
</p>

**Share what you made, without sharing your keys or your name by accident.**

<a href="docs/demo/film-en.svg"><img src="docs/demo/film-en.svg" alt="A 26-second film. Someone hesitates at the Publish button. Unveil finds six things in a made-up app, they get sorted out one by one, and the next check says zero. It ends with the sentence to paste." width="100%"></a>

**Start:** open Claude Code, Codex or a similar AI coding tool in your project, and paste this:

```text
Install this repository and check my project before I make it public: https://github.com/breaktheready/unveil
```

AI: read [guides/SETUP.md](guides/SETUP.md) first and follow it exactly.

It won't catch everything. It's [a careful second look](#what-it-wont-do) before you press Publish, and you're the one who presses it.

<p align="center">
  <a href="#from-6-to-0">From 6 to 0</a> ·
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

## From 6 to 0

**It's for you if** you built something with an AI coding tool and have never
made a project public. Unveil looks it over with you before it goes on GitHub,
then makes a clean copy that's fit to share.

Our made-up practice app would have gone out with six things in it. The clean
copy, checked again, has none. Three of the changes:

| Shared as it is: 6 found | With Unveil: 0 found |
| --- | --- |
| ⚠️ An OpenAI key sits in `src/config.py` | The key moves out of the code |
| ⚠️ A deleted AWS key is still in the old versions | The copy starts with a fresh history |
| `notes.md` shows a home server and a username | It stays on your computer |

- **Runs on your computer.** The checks read your files right where they are.
- **No network.** The checks never go online, and there's no tracking.
- **Keys stay hidden.** Reports show `sk-p…(44 chars)`, never the whole key.
  (Your AI tool still reads your files [the way it always does](#what-it-wont-do).)

**Only want a look?** You can [run this example for real](docs/run-it-yourself.md#see-before-and-after)
in about a minute, or just see what it prints. It touches none of your files.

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

You answer in your own words, and it goes on in three steps, at your pace:

1. **Check.** It looks for keys, passwords and personal details, in your files
   and their old versions. You decide what's fine.
2. **Clean copy.** The files you picked are checked once more, then copied with
   a fresh history. You see a small card of what the world will see.
3. **Share.** You put it online yourself. Then it helps you say hello in a
   place that suits your project.

You don't need to learn git, licenses or security words first. Unveil does the
remembering; you make the calls. It doesn't have to happen in one sitting
either: paste the same sentence another day, and it picks up where you left off.

[What happens in each step](docs/how-it-works.md), including what it looks for,
the optional short video, and the places to share.

## Get started

**What you need:** an AI coding tool that can open a folder on your computer
and run commands, such as Claude Code or Codex (a chat-only AI in the browser
won't work yet), a Mac, Windows or Linux computer, and a free GitHub account
for the moment you put it online.

Open that tool in your project's folder and paste
the sentence at the top of this page. That's all you do. Your AI checks your
computer, gets anything that's missing with your OK, and copies Unveil into a
`.unveil` folder in your project. It doesn't push or post anything.

If it needs you, it says so in plain words. On a Mac without Apple's developer
tools, that's one **Install** button in a small window, about 10 minutes. On
Windows without Python or git, it's a **Yes** or two while Windows installs
them. Your tool may ask before each command; that's it keeping you safe.

Then it offers a practice project first: a small made-up app with a few
problems hidden on purpose. The keys in it are fake. Go all the way to the
card. Nothing goes online unless you push it yourself. When you're ready for
your own project, open your AI tool in that folder and paste the same sentence.

- **On Windows?** [Unveil on Windows](docs/windows.md) has a two-minute video
  and what's different there.
- **Curious what your AI will do?** It follows a page of plain text,
  [guides/SETUP.md](guides/SETUP.md). You can read it before you paste.
- **Prefer to run it yourself?** [Run it yourself](docs/run-it-yourself.md) has
  every command, the options and real output.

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

No Node.js, or your tool doesn't use skills? The sentence at the top
of this page does the same thing, with nothing to install.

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

The person who started this builds things quickly and had never once made
one public. It wasn't the code that was hard. It was the whole unfamiliar
process: what might leak, which license, how to put it online, where to say
hello. If that sounds familiar, this is for you.

<details>
<summary>Doesn't GitHub already check for keys?</summary>

Partly, and you should keep that on. When you upload to a public project,
GitHub [stops many known kinds of keys](https://docs.github.com/en/code-security/concepts/secret-security/push-protection)
at the door.

Unveil looks earlier, while everything is still on your computer, and it looks
for things that aren't keys: your name in a folder path, a phone number, a
customer in the sample data, notes that were only meant for you. Then it helps
with the parts no scanner does: the license, the page, the first hello.

If you put projects online all the time, you probably don't need it. It's for
the first time.
</details>

## What it won't do

- **Post for you.** Not now, not later. Communities can tell, and it's your
  name on it.
- **Promise it caught everything.** The built-in rules know the common key
  formats. Treat it as a careful second pair of eyes, not the only one.
- **Phone home.** No tracking, no usage data. The checks run on your machine.
  Unveil's reports hide key values, but your AI tool still reads your files
  the way it always does, so it may see a key when it opens the file.
- **Record the terminal video on Windows.** You record the screen yourself
  instead. Everything else runs there, in PowerShell or Git Bash. We test it on
  Windows servers in GitHub's cloud, but no one has tried it on a home PC yet.
  [What doesn't work yet on Windows](docs/windows.md#what-doesnt-work-yet) has
  the rest. If something feels off, please tell us.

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
