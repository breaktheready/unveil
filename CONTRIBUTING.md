# Contributing

Most useful right now:

- **Where you got stuck.** No code needed: [tell us in your own words](https://github.com/breaktheready/unveil/issues/new?template=stuck.yml).
- **A place to share that you know well.** A short guide in `channels/`, like
  the ones already there. Plain text only, no commands to run. No code needed.
- **A case the scanner misses or flags wrongly.** Add a test in
  `tests/test_scan.py` with a fake value built by string concatenation.

Before opening a PR with code: `python3 -m unittest discover -s tests`.

Changes to `guides/`, `channels/` or `.github/` need a maintainer review,
because AI tools follow these files.

## 한국어로 참여하기

한국어로 써도 괜찮아요.

- **막힌 곳 알려 주기:** 코드는 몰라도 돼요. [막힌 곳 알려 주기](https://github.com/breaktheready/unveil/issues/new?template=stuck.yml)에 편한 말로 남겨 주세요.
- **잘 아는 공유 장소 안내서:** `channels/`에 있는 다른 안내서처럼 짧은 글이면 돼요. 명령어는 넣지 말아 주세요.
- **확인에서 놓치거나 잘못 잡은 사례:** 코드를 쓸 수 있다면 `tests/test_scan.py`에 테스트를 더해 주세요. 가짜 값은 문자열을 이어 붙여 만들어요.
