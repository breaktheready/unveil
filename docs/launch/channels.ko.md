# 채널별 글과 올리는 순서

초안이에요. 내 말투로 고쳐서 직접 올려 주세요. 채널마다 지킬 규칙은
[`channels/`](../../channels/)에 있어요.

## 순서

한꺼번에 올리지 말고, 한 곳에서 들은 이야기를 고친 다음 다음 곳으로 가요.

| 순서 | 채널 | 왜 이 자리인가 | 첨부 |
| --- | --- | --- | --- |
| 1 | Disquiet | 만든 이야기를 반겨 주고, 처음 공개하는 사람도 많아요 | 대표 이미지 `scene-ko.png`, 본문 `film-ko.gif` |
| 2 | GeekNews | 개발자가 직접 돌려 보고 허점을 알려 줘요 | 첨부 없이 저장소 링크. README 첫 화면의 영상이 대신해요 |
| 3 | Show HN | 앞의 두 곳에서 나온 문제를 고친 뒤에 가요 | 첨부 없이 저장소 링크 |
| 4 | Product Hunt | 제대로 된 첫 등록은 한 번뿐이라 마지막이에요 | `scene-en.png`, `quick-en-before.png`, `quick-en-after.png`, 움직이는 그림은 `film-en.gif` |

자산은 모두 `docs/demo/`에 있어요. 링크드인은 1번과 같은 날 올려도 괜찮아요
([한국어](linkedin.ko.md), [영어](linkedin.en.md)).

## 1. Disquiet

**제목**

```text
공개하기 버튼 앞에서 늘 멈춰서 만든 도구, Unveil
```

**본문**

```text
AI로 만드는 건 쉬워졌는데, 공개는 한 번도 못 해 봤어요.
키가 남아 있을까 봐, 내 이름이 보일까 봐요.

그래서 올리기 전에 AI와 같이 살펴보고, 깨끗한 사본을 만들어 주는 무료 오픈소스를 만들었어요.
연습용 가짜 앱을 돌려 보면 여섯 가지가 나오고, 정리한 뒤엔 0개예요.

흔한 키 형식을 아는 정도라 다 잡지는 못해요. 아직 초기예요.
공개하려다 막힌 적 있다면, 어디였는지 들려주세요.

https://github.com/breaktheready/unveil
```

## 2. GeekNews

**제목**

```text
Show GN: Unveil - 첫 공개 전에 키와 개인 정보를 AI와 함께 살펴보는 오픈소스
```

**본문**

```text
프로젝트를 처음 공개하려니 뭐가 새어 나갈지 몰라서 만들었습니다.

- 지금 파일과 커밋 기록에서 키, 전화번호, 내부 주소, 사용자 이름이 든 경로를 찾습니다
- 고른 파일만 담고 기록을 새로 시작한 사본을 만듭니다
- 파이썬 표준 라이브러리만 쓰고, 검사 중 네트워크에 접속하지 않으며, 결과에서 키를 가립니다

흔한 키 형식 위주라 놓치는 것이 있습니다. 공개를 자주 하는 분께는 필요 없을 수 있습니다.
설치 없이 구경하려면 저장소를 받아 python3 unveil/checks/demo.py --lang ko 를 실행하면 됩니다.

https://github.com/breaktheready/unveil
```

## 3. Show HN

⚠️ Hacker News는 AI가 쓰거나 다듬은 글을 받지 않아요. 아래 본문은 **그대로 붙여 넣지
말고**, 무슨 이야기를 할지만 보고 처음부터 내 손으로 써 주세요. 제목도 내 말로 한 번
더 고쳐요. 추천을 부탁하는 것도 안 돼요.

**제목** (80자 이내)

```text
Show HN: Unveil – Check a project for keys and personal info before publishing
```

**링크:** `https://github.com/breaktheready/unveil`

**첫 댓글에 담을 이야기** (참고용)

```text
I build a lot of small things and had never made one public. I didn't know what might leak.

Unveil is a few Python scripts (standard library only, no network calls) plus plain-text guides your AI coding tool follows. It checks files and git history, then makes a clean copy with a fresh history. You push it yourself.

It only knows common key formats, so it will miss things. I'd like to hear what it missed for you.
```

## 4. Product Hunt

**이름:** Unveil

**한 줄 소개** (60자 이내)

```text
Look before you publish your first project
```

**본문**

```text
You built something with AI and want to share it. Unveil looks for keys, names and private notes first, then makes a clean copy that's fit to share. Free and open source. The checks run on your computer.
```

**메이커 댓글**

```text
Hi, I made Unveil because I kept stopping at the Publish button.
You paste one sentence into your AI coding tool. It asks, you decide, and you press the button yourself.
In the practice app it finds six things, and zero after the cleanup.
It's early and it won't catch everything. Where did you get stuck the first time you shared something?

Unveiled.
```

## 올리기 전에

- 저장소가 공개 상태이고, 이번 변경이 `main`에 들어가 있나요?
- 로그인하지 않은 창에서 README의 영상이 움직이나요?
- 올린 날 몇 시간은 댓글에 답할 수 있나요?
