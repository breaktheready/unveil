**English** · [한국어](run-it-yourself.ko.md)

# Run it yourself

For people who'd like to see the commands, or try them in a terminal. You
don't need this page to use Unveil: your AI runs all of it for you. You need git
and Python 3.9 or newer. On Windows, type `py` instead of `python3`.

## See before and after

This runs a made-up example for real, in about a minute, and touches none of
your files:

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
python3 unveil/checks/demo.py
```

1. **Before.** A small made-up app is about to go online. Unveil finds six
   things in it, two of them easy to miss: a key in the code, and one that was
   deleted long ago.
2. **Fix.** The key leaves the code. Private notes stay home. A license goes in.
3. **After.** The clean copy is checked again. Nothing found.
4. **Yours.** You get the sentence to paste for your own project.

This is what it prints. In a terminal it's in color.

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

<a href="demo/quick-en.svg"><img src="demo/quick-en.svg" alt="A terminal: six findings before, the fixes, nothing found after, the card, and the sentence to paste" width="100%"></a>
</details>

## Go through it step by step

The whole journey in a terminal, about a minute, with the practice project:

<img src="demo/demo.svg" alt="A terminal: the check finds a key, then All clear, the clean copy, the card, where you left off, and the share page" width="100%">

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
screens in Korean (they also follow the system language, and on
Windows the region). `--json`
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
git -C "$HOME/unveil-practice" add LICENSE
python3 unveil/checks/publish.py ~/unveil-practice ~/receipt-buddy --deny leave-out.txt --author-name Mina --author-email mina@users.noreply.github.com
python3 unveil/checks/card.py ~/receipt-buddy
```

`publish.py` checks again before it copies, and stops if the key is still
there. `~/receipt-buddy` is the clean copy; nothing is pushed.

## Get the badge

If the clean copy checks out with nothing found, this gives you an "Unveiled ✓"
line for your README. The badge links to Unveil.

```sh
python3 unveil/checks/card.py ~/receipt-buddy --badge --save ~/unveil-practice
```

`--save` puts the picture in your project at `docs/unveiled.svg`, so it doesn't
depend on another site. Without it nothing is written, and you also get a line
whose picture comes from shields.io. Paste the line, `git add` the picture, and
run the `publish.py` command again with `--again`. Exit code is `0` with a badge
and `1` when there's still something to look at. Things in `.env` or an old
version count here, because the badge speaks for everything people can see.

## Check before every push

In the project you push from:

```sh
python3 unveil/checks/prepush.py install my-project
python3 unveil/checks/prepush.py remove my-project
```

`install` adds a git pre-push hook: one file in `.git/hooks`, which is never
pushed. It holds a push back when the commits in it have something to look at,
`.env` and old versions included. Mark a harmless one in `.unveilignore`, the same
way as for `scan.py`. `--lang ko` makes it speak Korean from then on.

If there's a pre-push hook already, nothing changes. Add `--keep-mine` to run
both: yours is kept as `pre-push.before-unveil`, and `remove` puts it back. If the
project keeps its hooks elsewhere (`core.hooksPath`, as Husky does), you get a line
to add there yourself.

The hook starts Unveil from where it is now, so keep that folder. If it's gone,
pushes stop and say so. `git push --no-verify` skips the check once. That's for
when you've looked and you're sure.

## The other scripts

The other scripts are `checks/demo.py` ([before and after](#see-before-and-after)),
`checks/show.py` (the optional short video),
`checks/share.py` (the post page) and `checks/where.py` (where you left
off, for coming back another day). The step-by-step instructions the AI follows are
in [`guides/`](../guides/), and the places to share are in
[`channels/`](../channels/).
