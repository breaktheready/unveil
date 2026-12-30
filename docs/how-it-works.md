**English** · [한국어](how-it-works.ko.md)

# What happens in each step

For people who'd like to know what happens after they paste the sentence.

You paste one sentence, and your AI walks you through three steps: check,
clean copy, share. You talk the way you normally would. It checks, it explains,
and it asks before anything goes public. The safety check comes first, because
everything else waits on it.

There's [an example conversation](../README.md#how-it-feels) on the front page.

## Getting ready

Your AI checks your computer, gets anything that's missing with your OK, and
copies Unveil into a `.unveil` folder in your project. It doesn't push or post
anything.

If it needs you, it says so in plain words:

- **On a Mac without Apple's developer tools:** one **Install** button in a
  small window, then about 10 minutes.
- **On Windows without Python or git:** a **Yes** or two while Windows installs
  them.
- **On Linux without them:** one command it shows you, because it needs your
  password.

Your tool may ask before each command. That's it keeping you safe.

Then it offers a practice project first: a small made-up app with a few
problems hidden on purpose. The keys in it are fake. Go all the way to the
card. Nothing from practice goes online. When you're ready for your own
project, open your AI tool in that folder and paste the same sentence.

## 1. Check

It looks for keys, passwords, phone numbers, private network addresses and home
folder paths, in your files and their old versions, plus location data in JPEG
photos.

Then your AI reads the files for what only a person would notice, like a
customer's name.

No license yet? It asks one or two plain questions and suggests one.

## 2. Clean copy

It checks the files you picked once more, and stops if a key is still there.
Then it makes a separate copy with only those files and a fresh history. After that it shows you what the world will see: a
small card with your project's name on it, like the one near the end of
[this output](run-it-yourself.md#see-before-and-after).

Your project's own files only change when you say yes to a fix. Nothing goes
online until you say so, and you press the last button.

If you like, it also offers a short video of your project at work before it
goes online, made with made-up values. You watch it first. Saying no is fine.
It needs a small recording tool called VHS; your AI tells you if it's missing.
(On Windows, [you record the screen yourself](windows.md#what-doesnt-work-yet).)

## 3. Share

You put it online yourself. Then it helps you say hello. It suggests one or two
places that suit your project (Show HN, Reddit, Product Hunt, GeekNews,
Disquiet), tells you the local rules, and helps with a first draft in that
place's style. Hacker News asks for no AI-written text, so there it asks you
questions and you write.

It opens that site's "new post" page, with the title and link filled in where
the site allows it. You sign in, read it once more, and press the button
yourself.

## A check before every push

The first time is behind you, and you'll keep changing the project. If you like,
Unveil can look at every push before it goes out. In the folder you push from,
tell your AI:

```text
Set up Unveil to check this project every time I push.
```

After that you don't have to remember anything. If a push has a key or something
personal in it, it stops, nothing goes online, and you see what to fix. Key
values stay hidden. If it's all fine, you see one line and the push goes on.

- **To take it out,** say "take out the Unveil push check".
- **Already have a pre-push hook?** (That's git's name for a check like this.)
  Yours isn't overwritten. Unveil changes nothing and asks first; you can keep
  both, and yours comes back as it was if you take Unveil's out.
- **It's stricter than the first check.** A clean copy leaves `.env` and old
  versions behind. A push doesn't, so here they count.

What it won't do: look again at what's already online, read your commit messages,
open files over 2 MB (it names them), or cover another computer or edits made on
github.com. Some AI tools run git with these checks switched off, so push from
your own terminal rather than letting the AI do it. It's one more look, not a guarantee. On Windows it uses the small
shell that comes with Git, and [no one has tried it on a home PC yet](windows.md#what-doesnt-work-yet).

The commands are in [Run it yourself](run-it-yourself.md#check-before-every-push).

## A badge for your README

When the check of your clean copy finds nothing at all, you can add this to your
README:

[![Unveiled ✓](../templates/unveiled.svg)](https://github.com/breaktheready/unveil)

Just say "give me the Unveiled badge". The picture is a small file in your own
project, so it doesn't depend on another site. The badge links to Unveil, so the
next person who hesitates at the Publish button can find it.

It says you checked that day. It isn't a promise that the project is safe, it
doesn't notice later changes, and since it's only a line in a README, nobody
verifies it.

## Coming back another day

It doesn't have to happen in one sitting. Paste the same sentence, and it picks
up where you left off.

## Under the hood

It's small: a few Python scripts (standard library only, no network calls) that
scan your files and git history and make a clean copy, plus plain-text guides
your AI tool follows. It never pushes or posts.

The guides are in [`guides/`](../guides/), and the places to share are in
[`channels/`](../channels/). To run the scripts without an AI, see
[Run it yourself](run-it-yourself.md).
