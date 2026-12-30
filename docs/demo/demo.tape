# Unveil demo: check -> clean copy -> the card -> share.
# Uses the practice project, so every key on screen is fake.
#
# Make it (from the repo root; needs vhs, https://github.com/charmbracelet/vhs):
#   vhs docs/demo/demo.tape
# Or without vhs, with ffmpeg:
#   python3 docs/demo/tape.py
# It writes docs/demo/demo.gif and docs/demo/demo.mp4 and works in /tmp/unveil-demo.
# docs/run-it-yourself.md shows demo.svg, the same GIF inside an SVG. Only tape.py writes that one.

Output docs/demo/demo.gif
Output docs/demo/demo.mp4

Set Shell "bash"
Set FontSize 16
Set Width 1600
Set Height 1080
Set Padding 32
Set Theme "Catppuccin Mocha"
Set WindowBar Colorful
Set TypingSpeed 22ms
Set PlaybackSpeed 1.0

# Quiet setup: a fresh folder with Unveil in it as .unveil, like SETUP.md does.
Hide
Type `export UNVEIL_COLOR=always KIT="$PWD" PS1='$ ' && rm -rf /tmp/unveil-demo && mkdir /tmp/unveil-demo && cd /tmp/unveil-demo && ln -s "$KIT" .unveil && clear`
Enter
Sleep 500ms
Show

Type "# A small made-up app, with a few problems hidden on purpose."
Enter
Type "python3 .unveil/checks/practice.py unveil-practice"
Enter
Sleep 2s

Type "clear" Enter
Type "# 1. Look before you share. Old versions too."
Enter
Type "python3 .unveil/checks/scan.py --no-gitleaks unveil-practice"
Enter
Sleep 6s

# What the AI does with your OK: the key leaves the code, notes.md stays home.
Hide
Type `printf 'import os\n\nAPI_KEY = os.environ["OPENAI_API_KEY"]\n' > unveil-practice/src/config.py && git -C unveil-practice commit -qam "Read the key from the environment" && clear`
Enter
Sleep 500ms
Show

Type "# You decided: the key moves out of the code, notes.md stays home."
Enter
Type "echo notes.md > leave-out.txt"
Enter
Type "python3 .unveil/checks/scan.py --no-gitleaks --deny leave-out.txt unveil-practice | head -1"
Enter
Sleep 3s
Type "# No license yet. You picked MIT, with your name on it."
Enter
Type "python3 .unveil/checks/license.py write unveil-practice --pick mit --name Mina"
Enter
Sleep 2s
Hide
Type "git -C unveil-practice add LICENSE"
Enter
Show
Type "# 2. A clean copy with a fresh history."
Enter
Type "python3 .unveil/checks/publish.py unveil-practice receipt-buddy --deny leave-out.txt --author-name Mina --author-email mina@example.com | tail -3"
Enter
Sleep 4s

Type "clear" Enter
Type "# 3. The card: what the world will see."
Enter
Type "python3 .unveil/checks/card.py receipt-buddy"
Enter
Sleep 6s

Type "clear" Enter
Type "# Back another day? It knows where you left off."
Enter
Type "python3 .unveil/checks/where.py --deny leave-out.txt unveil-practice"
Enter
Sleep 5s

Type "clear" Enter
Type "# 4. Share. The post page opens with the title and link. You press the button."
Enter
Type `python3 .unveil/checks/share.py --site hn --title "Show HN: Receipt Buddy" --url https://github.com/mina/receipt-buddy`
Enter
Sleep 6s

Hide
Type "cd / && rm -rf /tmp/unveil-demo"
Enter
