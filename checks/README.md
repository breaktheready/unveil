# How the checks fit together

[한국어로 읽기](#한국어로-읽기)

For contributors. Everything here serves one flow:

**find → clean up → check again → stamp**

| Step | What happens | Where |
|---|---|---|
| Find | Look for keys and personal details, in files and old versions | [`scan.py`](scan.py) |
| Clean up | Add a license, then make a separate copy with a fresh history | [`license.py`](license.py), [`publish.py`](publish.py) |
| Check again | Look at the picked files before copying, at the finished copy before the badge, and at every later push if you want | [`publish.py`](publish.py), [`card.py`](card.py) `--badge`, [`prepush.py`](prepush.py) |
| Stamp | Give the Unveiled badge, only when nothing is left | [`card.py`](card.py) `--badge` |

Every "check again" uses the same functions in `scan.py`, so a new rule counts
at every step. Fixing something in the project itself isn't a script: the
person decides, and their AI follows [`guides/review.md`](../guides/review.md).

The rest sits around that flow:

- **Under it:** [`rules.py`](rules.py) is what to look for.
  [`words.py`](words.py) is what the scripts say, in English and Korean.
- **Beside it:** [`where.py`](where.py) says how far someone got.
  [`practice.py`](practice.py) makes a made-up project to try.
  [`demo.py`](demo.py) runs the flow on it, up to the second check.
  `card.py` without `--badge` previews what the world will see, and
  [`show.py`](show.py) helps with an optional video.
- **After it:** [`share.py`](share.py) gets the first post ready.

People see this as three steps: [check, clean copy, share](../docs/how-it-works.md).

## Where to make a change

| You want to | Open |
|---|---|
| Catch something new | `rules.py`. [The steps are here](../CONTRIBUTING.md#add-a-detection-rule) |
| Change how files and old versions are read | `scan.py` |
| Change what stays out of the copy | `RISKY_FILES` in `rules.py` for private files, `DEFAULT_DENY` in `publish.py` for the rest |
| Change a message | `words.py`, in both languages |

Please keep the file names. People paste commands like `checks/scan.py`, and
the guides and installed push checks point to them too.

## 한국어로 읽기

코드를 고쳐 보려는 분을 위한 지도예요. 여기 있는 파일은 모두 이 흐름 하나를 위해 있어요.

**찾기 → 정리 → 다시 확인 → 도장**

| 단계 | 하는 일 | 파일 |
|---|---|---|
| 찾기 | 파일과 예전 기록에서 키와 개인정보를 찾아요 | `scan.py` |
| 정리 | 라이선스를 넣고, 기록을 새로 시작한 사본을 따로 만들어요 | `license.py`, `publish.py` |
| 다시 확인 | 복사하기 전에 고른 파일을, 배지를 주기 전에 완성된 사본을 다시 봐요. 원하면 그 뒤로 push할 때마다 봐요 | `publish.py`, `card.py --badge`, `prepush.py` |
| 도장 | 아무것도 안 남았을 때만 Unveiled 배지를 줘요 | `card.py --badge` |

다시 확인할 때도 늘 `scan.py`의 같은 함수를 써요. 그래서 규칙을 하나 더하면 모든 단계에
적용돼요. 프로젝트 자체를 고치는 스크립트는 없어요. 사람이 정하면 AI가
[`guides/review.md`](../guides/review.md)를 보고 도와요.

- **흐름을 받쳐요:** `rules.py`는 무엇을 찾을지, `words.py`는 화면에 나오는 말이에요.
- **흐름 옆에 있어요:** `where.py`는 어디까지 했는지 알려 주고, `practice.py`는 연습용
  프로젝트를 만들어요. `demo.py`는 거기서 다시 확인하기까지 한 번에 보여 줘요. `--badge` 없는
  `card.py`는 남들이 보게 될 모습을, `show.py`는 선택형 짧은 영상을 맡아요.
- **흐름 다음이에요:** `share.py`는 첫 글을 준비해요.

쓰는 분들에게는 [확인, 깨끗한 사본, 알리기](../docs/how-it-works.ko.md) 세 단계로 보여요.

새로 찾을 것은 `rules.py`에([더하는 방법](../CONTRIBUTING.md#탐지-규칙-하나-추가하기)),
화면에 나오는 말은 `words.py`에 두 언어로 넣어요. 파일 이름은 그대로 두세요. 사람들이
`checks/scan.py` 같은 명령을 붙여 넣고, 가이드와 이미 설치된 push 확인도 그 경로를 써요.
