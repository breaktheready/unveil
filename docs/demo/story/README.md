# Story video (Korean and English)

A 37-second story version of the demo: wanting to share for the first time
and not knowing where to start, a
few words with the AI, the card being unveiled, and the last step left to you.
Everything in it is made up: the project, the key and the file names.

How it's made (nothing here runs in the kit itself):

- `story.html` draws each moment; `render(t)` shows the frame at second `t`.
  Open it with `?lang=en` for the English words.
- `render.js` steps through it with headless Chromium (needs `puppeteer-core`)
  and saves 30 frames a second. Set `STORY_LANG=en` for English.
- `music.py` writes the quiet background music (needs `numpy`).
- Then: `ffmpeg -framerate 30 -i frames/%05d.jpg -i music.wav -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest story-ko.mp4`

The Korean font is Noto Sans CJK KR.
