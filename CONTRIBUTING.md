# Contributing

[한국어로 읽기](#한국어로-참여하기)

For people who'd like to help make Unveil better. Only want to use it? Start at
the [README](README.md).

Unveil gets better when someone says "it missed this" or "I got lost here".
You don't need to be a developer, and small is good. One sentence about where
you got stuck counts. So does one new rule.

Pick whichever sounds like you:

| You have | What to do | Code? |
|---|---|---|
| A spot that confused you | [Tell us about it](#tell-us-where-you-got-stuck) | No |
| A key or private detail the check missed | [Suggest a rule](#add-a-detection-rule), or add it yourself | Only if you want to |
| A community you know well | [Write a short guide to it](#add-a-guide-for-a-place-to-share) | No |

English or Korean, both are fine. If you'd rather talk than type commands, open
your copy of this repo in an AI coding tool and say:

```text
Read AGENTS.md and CONTRIBUTING.md, then help me add a detection rule for <service> keys. Go one step at a time.
```

## Tell us where you got stuck

1. Open [I got stuck](https://github.com/breaktheready/unveil/issues/new?template=stuck.yml).
   You need a free GitHub account.
2. Pick where it stopped, and say what happened in your own words.
3. If there was a message on screen, paste it. Unveil's own reports hide key
   values. Folder paths and addresses do show, so take a quick look first.

That's a complete contribution. You don't have to know the cause or the fix.

## Add a detection rule

⚠️ Never put a real key in an issue, a test or a pull request, even one you've
turned off. If one slips out, turn it off on the site that made it first. Then
clean up.

**Don't want to write code?** [Suggest it here](https://github.com/breaktheready/unveil/issues/new?template=detection-rule.yml).
Describe the shape, like "starts with `acme_`, then 32 letters and numbers", and
someone else can write the rule.

**Want to add it yourself?** You change one file, `checks/rules.py`, and add one
entry. The name, the hiding, the Korean and the tests all come from that entry.
Get [your own copy set up](#get-your-copy-and-run-the-tests) first. The example
below is for a made-up service called Acme, so swap in the real name and shape.

**1. Add the entry.** Open `checks/rules.py`, find the list `RULES`, and put this
next to a similar one:

```python
    Rule("acme-key", "Acme API key", "Acme API 키",
         r"\b(acme_[A-Za-z0-9]{32})\b",
         finds=["acme" + "_" + "aB3d" * 8],
         skips=["acme_short"]),
```

| Part | What it is |
|---|---|
| `"acme-key"` | A short id: small letters, numbers and `-` |
| `"Acme API key"`, `"Acme API 키"` | The name people see, in English and Korean. Not sure of the Korean? Make your best guess and say so in the pull request |
| `r"\b(acme_...)\b"` | The pattern. The part in parentheses is the value, and it's hidden in the report |
| `finds` | Made-up values the rule must catch. Build them from pieces, as above, so this repo doesn't look like it's leaking a key |
| `skips` | Values that only look similar and must not be caught |

Use the service's own docs for the shape if you can. The more exact the
pattern, the fewer false alarms.

**2. Run the tests.** You don't write one. They try your `finds` and `skips`, and
check that no other rule claims the same value and that the value stays hidden.

```sh
python3 -m unittest discover -s tests -p "test_rules.py"
```

`OK` at the end means your rule works. If not, look for your rule's id in what it
prints:

| It says | It means |
|---|---|
| `[] != ['acme-key']` | The pattern doesn't catch your made-up value. Often the length is off by one |
| `['openai-key', 'acme-key'] != ['acme-key']` | Another rule catches it too. See below |
| `test_look_alikes_stay_quiet` failed | The pattern is too wide, and catches something in `skips` |

That's all. Before you open the pull request, run
[all the tests](#get-your-copy-and-run-the-tests) once.

<details>
<summary>When it's not quite that simple</summary>

- **Two rules find the same key.** This happens with keys that start with
  `sk-`, because the `openai-key` pattern is broad. See how that pattern skips
  `ant-` and `or-`, and add yours the same way.
- **It isn't a secret.** Things like phone numbers and folder paths are shown
  in full so people can judge them. Add `secret=False` to the entry, and the id
  to the short list in `test_a_rule_hides_its_value_unless_it_says_otherwise`,
  in `tests/test_rules.py`. That second step is on purpose: showing a value
  deserves a second look.
- **It's a whole file**, like `.env`. Add a line to `RISKY_FILES`, further down in
  `checks/rules.py`: its name, then what it is in English and Korean. The clean
  copy leaves it out from then on, too.
- **The check flags something harmless.** Add the harmless value to that rule's
  `skips`, watch the test fail, then tighten the pattern. For a whole kind of
  harmless value, like `noreply@` addresses, look at `allow` in the `email` rule.
- **A pattern can't describe it**, like the location inside a photo. That needs
  code in `checks/scan.py` and a test in `tests/test_scan.py`. Look at
  `test_photo_gps`, or suggest it and we'll work it out together.

</details>

## Add a guide for a place to share

If you know how people talk in a community, and what makes them roll their
eyes, that's what we need. You can do this in the browser, on GitHub.

1. Read one that's there, like [`channels/reddit.md`](channels/reddit.md) or
   [`channels/geeknews.md`](channels/geeknews.md) (in Korean).
2. Add a file to `channels/`, named after the place: `channels/your-place.md`.
   Write it in the language people use there.
3. Cover the same things: when you last checked the rules, who reads it, what
   lands well, the local rules, a good first post, and what to avoid.
4. Add a row to the table in [`channels/README.md`](channels/README.md). That's
   where the AI looks for places to suggest.

Keep it to plain text, with no commands to run. AI tools read these files, so
we check them carefully.

A new guide helps the AI suggest the place and draft the post. It doesn't open
the "new post" page yet. That part lives in `checks/share.py`, and it can come
later.

## Get your copy and run the tests

You need Python 3.9 or newer, and git. There's nothing else to install.

1. Press **Fork** at the top of the [Unveil page](https://github.com/breaktheready/unveil).
   That makes your own copy on GitHub.
2. Download it, with your GitHub name in place of `YOUR-NAME`:

   ```sh
   git clone https://github.com/YOUR-NAME/unveil.git
   cd unveil
   ```

3. Make your change ([which file does what](checks/README.md)), then run all the tests:

   ```sh
   python3 -m unittest discover -s tests
   ```

It takes about a minute, and you want to see `OK` at the end. A few skipped
tests are normal. On Windows, write `py` instead of `python3`.

If a test fails and you can't tell why, open the pull request anyway and paste
what you see. We can look at it together.

## Before you open a pull request

- [ ] It does one thing. Two ideas are easier to review as two pull requests.
- [ ] If you changed code, you ran the tests and pasted the last lines.
- [ ] There are no real keys, names or addresses. Fake keys are built from pieces.
- [ ] A new rule has made-up values in `finds` and look-alikes in `skips`.
- [ ] New on-screen text is in both English and Korean, in `checks/words.py`.
- [ ] `checks/` still uses only what comes with Python, and never goes online.

Changes to `guides/`, `channels/` or `.github/` need a maintainer review,
because AI tools follow these files. [AGENTS.md](AGENTS.md) has the full rules
and the writing style.

Found a security problem? Please don't open a public issue. See
[SECURITY.md](SECURITY.md).

## 한국어로 참여하기

Unveil을 같이 고쳐 보고 싶은 분을 위한 글이에요. 쓰기만 할 거라면
[README](README.ko.md)부터 보세요.

Unveil은 "이걸 놓쳤어요", "여기서 헷갈렸어요" 한마디로 좋아져요. 개발자가
아니어도 되고, 작아도 괜찮아요. 이슈도 PR(고친 내용을 보내는 것)도 한국어로 써 주세요.

명령어보다 말이 편하다면, 내려받은 Unveil 폴더를 AI 코딩 도구로 열고 이렇게 말해 보세요.

```text
AGENTS.md랑 CONTRIBUTING.md 읽고, <서비스> 키를 찾는 규칙을 추가하게 도와줘. 한 단계씩 같이 하자.
```

### 막힌 곳 알려 주기

코드는 몰라도 돼요. 무료 GitHub 계정만 있으면 돼요.

1. [막힌 곳이 있어요](https://github.com/breaktheready/unveil/issues/new?template=stuck.yml)를 열어요.
2. 어디서 멈췄는지 고르고, 무슨 일이 있었는지 편한 말로 적어요.
3. 화면에 나온 말이 있으면 붙여 넣어요. Unveil 결과에서 키 값은 가려져 있어요.
   폴더 경로나 주소는 그대로 보이니 한 번만 훑어봐 주세요.

이걸로 충분해요. 왜 그런지, 어떻게 고치는지는 몰라도 괜찮아요.

### 탐지 규칙 하나 추가하기

⚠️ 진짜 키는 이슈에도, 테스트에도, PR에도 넣지 마세요. 이미 꺼 둔 키도 안 돼요.
혹시 올라갔다면 키를 만든 사이트에서 먼저 끄고, 그다음에 지워 주세요.

**코드는 부담스럽다면** [여기에 제안만 해 주세요](https://github.com/breaktheready/unveil/issues/new?template=detection-rule.yml).
"`acme_`로 시작하고 뒤에 영문과 숫자 32자"처럼 모양만 알려 주면, 규칙은 다른 사람이
쓸 수 있어요.

**직접 해 보고 싶다면** 파일 하나, `checks/rules.py`에 항목 하나만 더하면 돼요. 이름도,
값 가리기도, 한국어도, 테스트도 그 항목에서 나와요. 먼저
[내 사본을 준비](#내-사본-받고-테스트-돌리기)해 주세요. 아래 Acme는 지어낸
서비스예요. 이름과 모양만 진짜 서비스에 맞게 바꾸면 돼요.

1. **항목 더하기.** `checks/rules.py`에서 `RULES` 목록을 찾아, 비슷한 규칙 옆에 넣어요.

   ```python
       Rule("acme-key", "Acme API key", "Acme API 키",
            r"\b(acme_[A-Za-z0-9]{32})\b",
            finds=["acme" + "_" + "aB3d" * 8],
            skips=["acme_short"]),
   ```

   | 부분 | 뜻 |
   |---|---|
   | `"acme-key"` | 짧은 id. 영어 소문자, 숫자, `-`만 써요 |
   | `"Acme API key"`, `"Acme API 키"` | 화면에 보일 이름. 영어, 한국어 순서예요 |
   | `r"\b(acme_...)\b"` | 키 모양(패턴). 괄호로 묶은 부분이 결과에서 가려져요 |
   | `finds` | 꼭 잡아야 하는 가짜 값. 위처럼 조각을 이어 붙여야 이 저장소가 키를 흘린 것처럼 보이지 않아요 |
   | `skips` | 비슷하지만 잡으면 안 되는 값 |

   모양은 되도록 그 서비스의 공식 문서를 보고 적어 주세요. 정확할수록 괜한 걸 덜 잡아요.

2. **확인하기.** 테스트는 따로 안 써도 돼요. `finds`와 `skips`를 알아서 돌려 보고, 다른
   규칙과 겹치지 않는지, 값이 잘 가려지는지까지 확인해요.

   ```sh
   python3 -m unittest discover -s tests -p "test_rules.py"
   ```

   끝에 `OK`가 나오면 규칙이 잘 돌아가는 거예요. 아니라면 나온 글에서 내 규칙 id를 찾아보세요.

   | 이렇게 나오면 | 이런 뜻이에요 |
   |---|---|
   | `[] != ['acme-key']` | 패턴이 가짜 값을 못 잡았어요. 글자 수가 하나 어긋난 경우가 많아요 |
   | `['openai-key', 'acme-key'] != ['acme-key']` | 다른 규칙도 같이 잡았어요. 아래를 봐 주세요 |
   | `test_look_alikes_stay_quiet` 실패 | 패턴이 너무 넓어서 `skips`에 있는 값까지 잡았어요 |

이게 다예요. PR을 열기 전에 [전체 테스트](#내-사본-받고-테스트-돌리기)만 한 번 돌려 주세요.

<details>
<summary>조금 다른 경우라면</summary>

- **다른 규칙과 겹쳐요.** `sk-`로 시작하는 키는 `openai-key` 규칙에도 같이 걸릴 수 있어요.
  그 패턴이 `ant-`와 `or-`를 건너뛰는 방식을 보고 똑같이 더해 주세요.
- **비밀값이 아니에요.** 전화번호나 폴더 경로는 보고 판단할 수 있게 그대로 보여 줘요. 항목에
  `secret=False`를 더하고, `tests/test_rules.py`의
  `test_a_rule_hides_its_value_unless_it_says_otherwise` 목록에도 id를 적어 주세요. 값을
  보여 주는 일이라 일부러 한 번 더 생각하게 해 뒀어요.
- **`.env`처럼 파일 자체가 문제예요.** `checks/rules.py` 아래쪽 `RISKY_FILES`에 한 줄
  더해요. 파일 이름, 영어 이름, 한국어 이름 순서예요. 깨끗한 사본에서도 저절로 빠져요.
- **괜찮은 값이 자꾸 잡혀요.** 그 값을 그 규칙의 `skips`에 먼저 넣고, 테스트가 실패하는 걸
  본 다음 패턴을 좁히면 돼요. `noreply@` 주소처럼 한 종류가 통째로 괜찮다면 `email` 규칙의
  `allow`를 참고해 주세요.
- **패턴으로는 설명이 안 돼요.** 사진 속 위치 정보 같은 거요. 이건 `checks/scan.py`에 코드가,
  `tests/test_scan.py`에 테스트가 필요해요. `test_photo_gps`를 참고하거나, 제안만 해 주셔도
  돼요. 같이 풀어 볼게요.

</details>

### 알릴 곳 안내서 추가하기

잘 아는 커뮤니티가 있다면, 거기서 어떤 글이 반갑고 어떤 글이 눈총을 받는지
알려 주세요. 코드 없이 GitHub 웹 화면에서도 할 수 있어요.

1. [`channels/geeknews.md`](channels/geeknews.md)처럼 이미 있는 안내서를 하나 읽어 봐요.
2. `channels/`에 그곳 이름으로 파일을 만들어요. 예: `channels/your-place.md`.
   그곳 사람들이 쓰는 언어로 쓰면 돼요.
3. 같은 내용을 담아요. 마지막으로 규칙을 확인한 때, 누가 읽는지, 잘 맞는 것, 지켜야 할 것,
   좋은 첫 글, 피할 것.
4. [`channels/README.md`](channels/README.md)의 표에 한 줄 더해요. AI가 여기를
   보고 알릴 곳을 추천해요.

명령어는 넣지 말아 주세요. AI 도구가 읽는 글이라 꼼꼼히 살펴보고 받아요. 새
안내서를 더해도 글쓰기 화면이 바로 열리지는 않아요. 그건 `checks/share.py`가 하는
일이라 나중에 따로 더하면 돼요.

### 내 사본 받고 테스트 돌리기

파이썬 3.9 이상과 git만 있으면 돼요. 따로 설치할 건 없어요.

1. [Unveil 페이지](https://github.com/breaktheready/unveil) 위쪽의 **Fork**를 눌러요.
   GitHub에 내 사본이 생겨요.
2. 내려받아요. `YOUR-NAME`은 내 GitHub 이름으로 바꿔 주세요.

   ```sh
   git clone https://github.com/YOUR-NAME/unveil.git
   cd unveil
   ```

3. 고친 다음([어느 파일이 무슨 일을 하는지](checks/README.md#한국어로-읽기)) 테스트를 전부 돌려요.

   ```sh
   python3 -m unittest discover -s tests
   ```

1분쯤 걸리고, 끝에 `OK`가 나오면 돼요. 몇 개를 건너뛰었다고 나와도 괜찮아요.
윈도우에서는 `python3` 대신 `py`라고 써요. 왜 실패하는지 모르겠다면, 나온 화면을
붙여서 그대로 PR을 열어 주세요. 같이 볼게요.

### PR 열기 전에

- [ ] 한 번에 한 가지만 바꿨어요.
- [ ] 코드를 바꿨다면 테스트를 돌렸고, 결과 마지막 몇 줄을 붙였어요.
- [ ] 진짜 키, 이름, 주소가 없어요. 가짜 키는 조각을 이어 붙여 만들었어요.
- [ ] 새 규칙에는 `finds`에 가짜 값이, `skips`에 비슷하지만 괜찮은 값이 있어요.
- [ ] 화면에 새로 나오는 말은 `checks/words.py`에 영어와 한국어를 둘 다 넣었어요.
- [ ] `checks/`는 여전히 파이썬 기본 기능만 쓰고, 인터넷에 접속하지 않아요.

`guides/`, `channels/`, `.github/`는 AI 도구가 따라 하는 파일이라 관리자가 한 번 더
봐요. 전체 규칙과 글 쓰는 말투는 [AGENTS.md](AGENTS.md)에 있어요. 보안 문제를
찾으셨다면 공개 이슈 대신 [SECURITY.md](SECURITY.md)를 봐 주세요.
