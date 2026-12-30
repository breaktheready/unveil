# The one-command demo, as a still picture and a short GIF, in Korean.
# Every key on screen is fake.
#
# Make it (from the repo root; needs vhs, https://github.com/charmbracelet/vhs):
#   vhs docs/demo/quick.tape
# It writes quick-ko.png and quick-ko.gif. docs/run-it-yourself.ko.md shows quick-ko.svg,
# which docs/demo/record.py makes, so this doesn't change that page.

Output docs/demo/quick-ko.gif

Set Shell "bash"
Set FontSize 16
Set Width 1400
Set Height 1240
Set Padding 32
Set Theme "Catppuccin Mocha"
Set WindowBar Colorful
Set TypingSpeed 22ms

# Quiet setup: a fresh folder with Unveil in it, like right after the download.
Hide
Type `export UNVEIL_COLOR=always KIT="$PWD" PS1='$ ' && rm -rf /tmp/unveil-quick && mkdir /tmp/unveil-quick && cd /tmp/unveil-quick && ln -s "$KIT" unveil && clear`
Enter
Sleep 500ms
Show

Type "python3 unveil/checks/demo.py --lang ko"
Enter
Sleep 6s
Screenshot docs/demo/quick-ko.png
Sleep 2s

Hide
Type "cd / && rm -rf /tmp/unveil-quick"
Enter
