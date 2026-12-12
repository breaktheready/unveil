# Contributing

Most useful right now:

- A case the scanner misses or flags wrongly. Add a test in
  `tests/test_scan.py` with a fake value built by string concatenation.
- A channel guide in `channels/` (how posting works on a site you know well).
  Plain text only, no commands to run.

Before opening a PR: `python3 -m unittest discover -s tests`.

Changes to `guides/`, `channels/` or `.github/` need a maintainer review,
because AI tools follow these files.
