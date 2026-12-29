<p align="center">
  <a href="./README.md"><img alt="English" src="https://img.shields.io/badge/English-d9d9d9"></a>
  <a href="./README.ko.md"><img alt="한국어" src="https://img.shields.io/badge/한국어-d9d9d9"></a>
</p>

<p align="center">
  <img src="docs/img/cover.ko.svg" alt="Unveil: 처음이어도 괜찮아요. AI와 한 걸음씩 공개해요" width="100%">
</p>

**만든 건 보여 주고, API 키와 내 이름은 지켜요.**

<a href="docs/demo/film-ko.svg"><img src="docs/demo/film-ko.svg" alt="26초 영상. 공개 버튼 앞에서 손이 멈춰요. Unveil이 연습용 앱에서 여섯 가지를 찾고, 하나씩 정리한 뒤 다시 확인하면 0이에요. 마지막에는 붙여 넣을 시작 문장이 나와요." width="100%"></a>

**이런 분을 위해 만들었어요.** AI 코딩 도구로 뭔가 만들었는데, 공개는 한 번도 안 해
본 분이요. GitHub에 올리기 전에 같이 살펴보고, 공개해도 되는 깨끗한 사본을 만들어 줘요.

**시작하기:** 내 프로젝트에서 Claude Code나 Codex 같은 AI 코딩 도구를 열고, 이 문장을 붙여 넣으세요.

```text
Unveil 시작하게 도와줘. https://github.com/breaktheready/unveil/blob/main/guides/SETUP.md 를 읽고 그대로 진행해 줘.
```

**6개에서 0개로.** 연습용 가짜 앱을 그대로 올렸다면 여섯 가지가 같이 나갔을 거예요.
깨끗한 사본에서는 하나도 안 나와요. 그중 세 군데만 보면 이래요.

| 지금 그대로 올리면: 6개 | Unveil과 함께라면: 0개 |
| --- | --- |
| ⚠️ `src/config.py`에 OpenAI 키가 그대로 있어요 | 키를 코드 밖으로 옮겨요 |
| ⚠️ 예전에 지운 AWS 키가 기록에 남아 있어요 | 사본은 기록을 새로 시작해요 |
| `notes.md`에 집 서버 주소와 사용자 이름이 보여요 | 내 컴퓨터에만 남겨요 |

- **내 컴퓨터에서 돌아가요.** 파일을 어디로 보내지 않고, 있는 자리에서 살펴봐요.
- **인터넷에 접속하지 않아요.** 확인하는 동안 밖으로 나가는 게 없고, 추적도 없어요.
- **키는 가려서 보여 줘요.** 결과에는 `sk-p…(44자)`처럼 앞부분만 나와요.
  (쓰던 AI 도구는 [평소처럼 파일을 읽어요](#이건-안-해요).)

**구경부터 하고 싶다면:** 위의 예시를 진짜로 돌려 봐요. 1분쯤 걸리고, 내 파일은 건드리지 않아요.

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
python3 unveil/checks/demo.py --lang ko
```

<sub>git과 파이썬이 필요해요. 윈도우에서는 `python3` 대신 `py`라고 쓰면 돼요.</sub>

<p align="center">
  <a href="#30초-만에-보기">30초 만에 보기</a> ·
  <a href="#이렇게-진행돼요">이렇게 진행돼요</a> ·
  <a href="#시작하기">시작하기</a> ·
  <a href="#이건-안-해요">이건 안 해요</a> ·
  <a href="CONTRIBUTING.md">함께 만들기</a>
</p>

<p align="center">
  <a href="https://github.com/breaktheready/unveil/actions/workflows/test.yml"><img alt="Tests" src="https://github.com/breaktheready/unveil/actions/workflows/test.yml/badge.svg"></a>
  <img alt="Works on Mac, Windows and Linux" src="https://img.shields.io/badge/works%20on-Mac%20%C2%B7%20Windows%20%C2%B7%20Linux-informational">
  <img alt="No tracking, checks run on your computer" src="https://img.shields.io/badge/tracking-none-brightgreen">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="Status: early" src="https://img.shields.io/badge/status-early-orange">
</p>

## 30초 만에 보기

1. **지금 그대로.** 작은 가짜 앱을 올리려는 참이에요. Unveil이 여섯 가지를 찾아요.
   코드 속 키도 있고, 예전에 지워서 잊고 있던 키도 있어요.
2. **정리.** 키는 코드 밖으로 옮기고, 혼자 볼 메모는 빼고, 라이선스를 넣어요.
3. **정리한 뒤.** 깨끗한 사본을 다시 확인해요. 이제 나오는 게 없어요.
4. **내 차례.** 내 프로젝트에서 붙여 넣을 문장을 알려 줘요.

`demo.py`를 돌리면 끝부분에 이런 화면이 나와요. 터미널에서는 색도 들어가요.

```text
 정리한 뒤  깨끗한 사본을 기록까지 다시 확인했어요. 찾은 것: 0개

공개하면 이렇게 보여요.

  ──────────────────────────────────────
  Receipt Buddy
  영수증 폴더를 깔끔한 월별 요약으로 바꿔 줘요.

  파일 4개 · 새 기록으로 시작 · MIT 라이선스
  ──────────────────────────────────────
  내 컴퓨터에 남는 것: .env, notes.md
```

<details>
<summary>처음부터 끝까지 전체 화면 보기</summary>

<!-- real output: demo -->
```text
Unveil 맛보기
Receipt Buddy라는 작은 가짜 앱을 GitHub에 올리려는 참이에요. 안에 든 키는 다 가짜예요.
임시 폴더에 만들었고, 벌써 깨끗이 치웠어요.

 지금 그대로  이대로 올리면 이것들도 같이 나가요. 찾은 것: 6개

  ! OpenAI API 키                    .env:1                       sk-p…(44자)
  ! OpenAI API 키                    src/config.py:2              sk-p…(44자)
  ! AWS 접근 키                      aws.txt                      AKIA…(20자)  (예전 버전에만 있어요)
  ! 환경 설정 파일                   .env                         .env
  ? 내부 네트워크 주소               notes.md:3                   192.168.0.12
  ? 사용자 이름이 보이는 폴더 경로   notes.md:4                   /Users/mina/

 정리  여기서는 대신 골랐어요. 내 프로젝트에서는 하나씩 직접 정해요.

  ✓ src/config.py의 키는 이제 환경 변수에서 읽어요
  ✓ notes.md는 내 컴퓨터에만 남아요
  ✓ MIT 라이선스를 넣어서 다른 사람도 쓸 수 있어요
  ✓ 새 기록으로 시작한 깨끗한 사본이라, 예전에 지운 키는 따라가지 않아요

 정리한 뒤  깨끗한 사본을 기록까지 다시 확인했어요. 찾은 것: 0개

공개하면 이렇게 보여요.

  ──────────────────────────────────────
  Receipt Buddy
  영수증 폴더를 깔끔한 월별 요약으로 바꿔 줘요.

  파일 4개 · 새 기록으로 시작 · MIT 라이선스
  ──────────────────────────────────────
  내 컴퓨터에 남는 것: .env, notes.md

아무것도 컴퓨터 밖으로 나가지 않았어요. 공개는 마음이 정해졌을 때 직접 하시면 돼요.

이제 내 프로젝트 차례예요

  내 프로젝트에서 AI 코딩 도구를 열고, 이 문장을 붙여 넣으세요:
  Unveil 시작하게 도와줘. https://github.com/breaktheready/unveil/blob/main/guides/SETUP.md 를 읽고 그대로 진행해 줘.

  직접 보고 싶다면 맨 끝에 내 폴더를 적으면 돼요. 읽기만 해요:
  python3 unveil/checks/scan.py my-project --lang ko
```
</details>

<details>
<summary>터미널에서 돌아가는 모습 보기</summary>

<a href="docs/demo/quick-ko.svg"><img src="docs/demo/quick-ko.svg" alt="터미널 화면: 정리 전 여섯 가지, 정리, 정리한 뒤 0개, 카드, 붙여 넣을 문장" width="100%"></a>
</details>

## 처음이면 왜 막막할까요

<p align="center">
  <a href="docs/demo/story/story-ko.mp4"><img src="docs/demo/story/story-ko.gif" alt="37초 이야기: 처음 공개하는 막막함, AI와 한 걸음씩, 카드, 그리고 내 몫으로 남은 마지막 한 걸음" width="640"></a>
  <br><sub>37초예요. 누르면 소리 있는 영상이 열려요.</sub>
</p>

AI랑 주말 몇 번 붙잡고 만든 게 잘 돌아가요. 이제 남들한테도 보여 주고 싶은데,
막상 공개하려니 손이 멈춰요.

- 코드 어딘가에 API 키가 그대로 박혀 있으면 어떡하지?
- 예전에 지운 비밀번호, 커밋 기록엔 아직 남아 있는 거 아냐?
- 라이선스는 또 뭘 골라야 하지?
- 긱뉴스나 Show HN엔 뭐라고 써서 올려야 안 민망하지?

해 본 사람한테는 별일 아닌데, 처음이면 모르는 말이 한꺼번에 쏟아져요.
그러다 "다음에 하지 뭐" 하고 접게 되죠.

Unveil은 이걸 **확인 → 깨끗한 사본 → 알리기** 세 단계로 나눠서, AI가 옆에서
하나씩 짚어 주게 해요. 어려운 용어 대신 평소 말로 묻고, 결정은 내가 해요.
공개 버튼도, 게시 버튼도 마지막엔 내가 눌러요.

## 이렇게 진행돼요

평소 쓰는 AI 도구에 맨 위의 문장을 붙여 넣어요. 잠깐 준비를 마치면, 대략 이런
대화가 오가요(예시예요).

> **AI:** 예전 기록까지 전부 훑어봤어요. 공개 전에 같이 볼 게 세 가지 있어요.
>
> 1. ⚠️ `src/config.py`에 OpenAI 키가 그대로 들어 있어요. 이대로 공개되면
>    누구나 이 키를 쓸 수 있어요. 원하시면 키를 코드 밖(환경 변수)에서 읽도록
>    바꿔 드릴게요. 이 키를 한 번이라도 온라인에 올린 적이 있다면, OpenAI
>    사이트에서 키를 꺼 두세요. 여기서 지우는 것만으로는 부족해요.
> 2. 예전에 지운 AWS 키가 커밋 기록에 남아 있어요. 깨끗한 사본은 기록을 새로
>    시작하니까, 이건 따라가지 않아요.
> 3. `notes.md`에 집 서버 주소가 적혀 있어요. 아마 괜찮을 것 같은데, 공개돼도
>    상관없을까요?
>
> 아직 아무것도 올리지 않았어요. 괜찮은 것만 알려 주시면 이어서 할게요.

우리말로 말을 걸면 화면에 나오는 글도 우리말이에요.

편하게 대답하면 돼요. 정리가 끝나면 공개할 파일만 담은 사본을 따로 만들고,
공개했을 때 어떻게 보일지 [위에서 본 카드](#30초-만에-보기) 한 장으로 보여 줘요.
거기에 내 프로젝트 이름이 들어가요.

GitHub에 올리는 건 내가 직접 해요. 그다음엔 어디에 알릴지 같이 골라요.
프로젝트에 맞는 곳 한두 군데를 추천하고, 그곳 분위기에 맞춰 첫 글 초안을 써
줘요. (Hacker News는 AI가 쓴 글을 받지 않아서, 거기서는 AI가 질문하고 글은 내가
써요.) 글쓰기 화면도 열어 주고, 긱뉴스·Hacker News·Reddit은 제목과 링크까지
채워 둬요. 로그인하고, 한 번 읽어 보고, 게시 버튼은 내가 눌러요.

git이나 라이선스, 보안 용어를 미리 공부할 필요는 없어요. 순서는 Unveil이
챙기고, 결정은 내가 해요. 한 번에 끝낼 필요도 없어요. 다른 날 같은 문장을
다시 붙여 넣으면, 하던 데서부터 이어서 가요.

## 세 단계, 내 속도대로

**1. 확인** 지금 파일은 물론 예전 커밋까지 뒤져서 API 키, 비밀번호, 전화번호,
회사·집 내부 네트워크 주소, 내 컴퓨터 폴더 경로를 찾아요. 지금 파일 속 JPEG
사진에 위치 정보가 들어 있는지도 봐요. 그다음 AI가 파일을 직접 읽으면서
고객 이름처럼 사람 눈으로만 알아챌 수 있는 것까지 살펴요. 라이선스가 없으면
쉬운 질문 한두 개로 맞는 걸 골라 줘요.

**2. 깨끗한 사본** 공개할 파일만 담고 커밋 기록을 새로 시작한 사본을 따로
만들고, 위의 카드로 공개될 모습을 미리 보여 줘요. 원래 프로젝트는 내가
고치자고 할 때만 바뀌어요.

원하면 프로젝트가 돌아가는 짧은 소개 영상도 만들어요. 화면에 나오는 값은
전부 지어낸 거고, 쓸지 말지는 내가 먼저 보고 정해요. 영상에는 VHS라는 작은
녹화 도구가 필요한데, 없으면 AI가 알려 줘요.

**3. 알리기** Show HN, Reddit, Product Hunt, 긱뉴스, 디스콰이엇 중에 내
프로젝트와 잘 맞는 곳을 골라 주고, 그곳 분위기에 맞는 첫 글을 같이 준비하고 지켜야 할
규칙을 알려 줘요. 글쓰기 화면까지 열어 주고, 게시는 내가 해요.

속은 단순해요. 파이썬 스크립트 몇 개와 AI가 읽는 안내서가 전부예요. 스크립트는
파이썬 기본 기능만 쓰고, 인터넷에 접속하지 않아요.

## 시작하기

Claude Code나 Codex처럼 내 컴퓨터에서 명령을 실행할 수 있는 AI 코딩 도구를
열고, 이 문장을 그대로 붙여 넣으세요.

```text
Unveil 시작하게 도와줘. https://github.com/breaktheready/unveil/blob/main/guides/SETUP.md 를 읽고 그대로 진행해 줘.
```

이게 끝이에요. AI가 컴퓨터 상태를 살펴보고, 빠진 게 있으면 챙기고, Unveil을
받아 와요. 내가 해야 할 일이 생기면 쉬운 말로 알려 줘요. 예를 들어 맥에 애플
개발자 도구가 없으면 작은 창이 뜨는데, **설치** 버튼 한 번 누르고 10분쯤
기다리면 돼요. 윈도우에 파이썬이나 git이 없으면, 윈도우가 설치하는 동안
**예**를 한두 번 누르면 돼요([윈도우에서 쓰기](docs/windows.ko.md)). AI 도구가 명령을 실행할 때마다 허락을 물을 수
있는데, 그건 나를 지키는 장치예요.

### 스킬로 한 번만 설치하기

쓰는 AI 도구가 스킬을 지원하고(Claude Code, Codex, Cursor 등) Node.js가 깔려
있다면, 터미널에서 한 번만 실행하세요.

```sh
npx skills add breaktheready/unveil -g
```

설치는 이게 끝이에요. 그다음부터는 평소 말하듯이 AI에게 말하면 돼요.
내 프로젝트 폴더에서 AI 도구를 열고, 이렇게 말해 보세요.

- "이 프로젝트 공개하는 거 도와줘."
- "깃허브에 올려도 괜찮을까?"
- "공개하기 전에 살펴봐 줘."

그러면 AI가 어떻게 진행되는지 먼저 설명하고, 확인 → 깨끗한 사본 → 알리기
순서로 한 단계씩 안내해요. 나는 질문에 답만 하면 돼요. 내가 말하기 전에는
아무것도 온라인에 나가지 않고, 마지막 버튼은 늘 내가 눌러요.

Node.js가 없거나 쓰는 도구가 스킬을 지원하지 않아도 괜찮아요. 위 문장을
붙여 넣으면 설치 없이 똑같이 돼요.

붙여 넣기 전에 AI가 뭘 할지 먼저 보고 싶다면, AI가 따라 하는 건 글 한
장이에요: [guides/SETUP.md](guides/SETUP.md). 파이썬과 git이 있는지 보고,
없으면 내 허락을 받아 깔고, Unveil을 내 프로젝트 안 `.unveil` 폴더로 받아
와요. 어디에 올리거나 글을 쓰지는 않아요.

처음이라면 연습 프로젝트부터 해 보길 권해요. 일부러 문제 몇 개를 숨겨 둔
작은 가짜 앱이고, 안에 든 키도 다 가짜예요. 카드가 나오는 데까지 가 보세요.
내가 직접 올리지 않는 한 온라인에는 아무것도 나가지 않아요.

<details>
<summary>윈도우에서 보기 (2분)</summary>

Unveil 스크립트를 GitHub 클라우드의 윈도우 컴퓨터에서 연습 프로젝트의 가짜 키로
돌린 화면이에요. 자막은 한국어와 영어예요. AI와 함께 쓸 때는 같은 단계를 AI
대화창에서 보게 돼요.

<a href="docs/demo/windows/windows-howto.mp4"><img src="docs/demo/windows/windows-howto.gif" alt="자막이 달린 윈도우 콘솔 화면: 컴퓨터 확인, 연습 프로젝트, 가려진 키를 찾고 고치기, 라이선스, 깨끗한 사본, 카드, 알릴 글" width="100%"></a>

<sub>예전 화면으로 찍은 영상이에요. 순서는 같고, 확인 결과 화면이 지금과 조금 달라요.</sub>

더 자세한 건 [윈도우에서 쓰기](docs/windows.ko.md)에 있어요.
</details>

준비가 되면 내 프로젝트 폴더에서 AI 도구를 열고, 같은 문장을 붙여 넣으면 돼요.

**필요한 것**

- 내 컴퓨터 폴더를 열고 명령을 실행할 수 있는 AI 코딩 도구 (웹에서 채팅만
  하는 AI로는 아직 안 돼요)
- 맥, 윈도우, 리눅스 중 하나의 컴퓨터
- 공개할 때 쓸 무료 GitHub 계정

<details>
<summary>직접 돌려보고 싶다면</summary>

연습 프로젝트로 처음부터 끝까지 돌려 본 터미널 화면이에요. 1분쯤 걸려요.

<img src="docs/demo/demo.gif" alt="터미널 화면: 확인에서 키를 찾고, 다 괜찮아요, 깨끗한 사본, 카드, 어디까지 했는지, 글쓰기 화면까지" width="100%">

<sub>예전 화면으로 찍은 영상이에요. 지금은 확인 결과에 요약과 다음에 할 일도 아래처럼 나와요.</sub>

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
python3 unveil/checks/practice.py ~/unveil-practice --lang ko
python3 unveil/checks/scan.py ~/unveil-practice --lang ko
```

윈도우에서는 `python3` 대신 `py`라고 쓰면 돼요. 나머지는 PowerShell에서도
똑같아요.

<!-- real output: scan -->
```text
파일과 예전 버전까지 살펴봤어요. 함께 볼 것이 3개 있어요. 그 밖에 3개는 저절로 빠져요.

  ──────────────────────────────────────
   !   1  공개 전에 고칠 것
   ?   2  한 번 볼 만한 것
   ✓   3  저절로 빠지는 것
  ──────────────────────────────────────

 !  이것부터 함께 정리해요
  OpenAI API 키                    src/config.py:2              sk-p…(44자)  [openai-key]

 ?  한 번 볼 만한 것, 대개는 괜찮아요
  내부 네트워크 주소               notes.md:3                   192.168.0.12  [private-ip]
  사용자 이름이 보이는 폴더 경로   notes.md:4                   /Users/mina/  [home-path]

 ✓  저절로 빠지는 것, 따로 할 일은 없어요
  환경 설정 파일                   .env                         .env  [risky-file]
  OpenAI API 키                    .env:1                       sk-p…(44자)  [openai-key]
  AWS 접근 키                      aws.txt                      AKIA…(20자)  (예전 버전에만 있어요)  [aws-access-key]

예전 버전에만 있는 건 따라가지 않아요. 깨끗한 사본은 새 기록으로 시작해요.
.env 같은 파일과 빼기로 한 파일은 내 컴퓨터에만 남아요.
이 키를 어디에도 올린 적이 없다면 괜찮아요. 올린 적이 있다면, 키를 만든 사이트에서 꺼 두세요.

이제 이렇게 하면 돼요
  1. 키나 비밀번호를 파일에서 빼 주세요: src/config.py:2
     프로그램이 환경 변수에서 읽게 바꾸면 돼요.
  2. ? 표시가 붙은 걸 봐 주세요. 공개돼도 괜찮으면 프로젝트 안의 .unveilignore 파일에
     private-ip:notes.md 처럼 한 줄 적어요. 안 괜찮으면 프로젝트 옆에 leave-out.txt를 만들어
     파일 이름을 적고, 다음부터 --deny leave-out.txt를 붙여요.
  3. 다시 확인해요. "다 괜찮아요"가 나오면 깨끗한 사본을 만들 차례예요.

직접 하기 번거로우면, 이 결과를 통째로 AI 코딩 도구에 붙여 넣고
"하나씩 같이 정리해 줘"라고 말해 보세요. 키 값은 가려져 있어요.

아무것도 컴퓨터 밖으로 나가지 않았어요. 어떤 게 괜찮은지 알려 주세요.
```

키 값은 가려서 보여주니 결과를 AI 채팅에 붙여 넣어도 괜찮아요. 주소나
폴더 경로 같은 나머지는 찾기 쉽게 그대로 보여 줘요. 내가 할
일이 없으면 종료 코드 `0`, 있으면 `1`이에요. `.env`나 예전 버전에만 있는 키처럼
저절로 빠지는 건 세지 않아요. `--deny 파일`로 빼기로 한 파일을 알려줄 수 있어요.
`--lang ko`를 붙이면 화면 글이 우리말로 나와요. `--json`은 기계가 읽는
형식, `--no-history`는 예전 커밋을 건너뛰어요. 터미널에서 직접 실행하면 제목과
중요한 줄에 색이 들어가요. 색이 싫으면 `NO_COLOR=1`을 설정하면 돼요. AI 도구가
실행할 때는 보통 색 없는 글자 그대로 받아요. 그래도 색 코드가 섞여 보이면 거기서도
`NO_COLOR=1`을 쓰면 돼요.
[gitleaks](https://github.com/gitleaks/gitleaks)가 깔려 있으면 같이 써요.

카드까지 가 보려면, 먼저 `src/config.py`의 키를 내 프로젝트에서 하듯이
고쳐 주세요(예를 들어 환경 변수에서 읽게). 그다음 `notes.md`는 내 컴퓨터에
두고, 라이선스는 MIT로 고른다면:

```sh
echo notes.md > leave-out.txt
python3 unveil/checks/license.py write ~/unveil-practice --pick mit --name Mina --lang ko
git -C ~/unveil-practice add LICENSE
python3 unveil/checks/publish.py ~/unveil-practice ~/receipt-buddy --deny leave-out.txt --author-name Mina --author-email mina@users.noreply.github.com --lang ko
python3 unveil/checks/card.py ~/receipt-buddy --lang ko
```

`publish.py`는 사본을 만들기 전에 한 번 더 확인하고, 키가 아직 있으면
멈춰요. `~/receipt-buddy`가 깨끗한 사본이고, 어디에도 올라가지 않아요.

다른 스크립트는 `checks/demo.py`(맨 위의 맛보기), `checks/show.py`(선택형 짧은 영상), `checks/share.py`(글쓰기 화면),
`checks/where.py`(다른 날 돌아왔을 때 어디까지 했는지)예요.
AI가 따라 하는 단계별 안내는 [`guides/`](guides/)에, 알릴 곳 안내는
[`channels/`](channels/)에 있어요.
</details>

## GitHub도 키를 검사해 주지 않나요?

일부는 해 줘요. 켜 두시는 게 좋고요. 공개 프로젝트에 올릴 때 GitHub이
[알려진 키를 문 앞에서 막아 줘요](https://docs.github.com/en/code-security/concepts/secret-security/push-protection).

Unveil은 그보다 먼저, 모든 게 아직 내 컴퓨터에 있을 때 봐요. 그리고 키가 아닌
것도 찾아요. 폴더 경로에 남은 내 이름, 전화번호, 예시 데이터에 섞인 고객 이름,
나만 보려고 적어 둔 메모 같은 것들이요. 라이선스 고르기, 소개 글, 첫인사처럼
검사 도구가 안 해 주는 일도 같이 해요.

공개를 자주 해 본 분이라면 아마 필요 없을 거예요. 이건 처음인 분을 위한
도구예요.

## 이건 안 해요

- **대신 글 올리기.** 지금도, 앞으로도 안 해요. 대신 쓴 글은 커뮤니티가 금방
  알아채고, 그 글에는 내 이름이 걸려 있으니까요.
- **다 잡았다고 장담하기.** 기본 규칙은 흔한 키 형식만 알아요. 한 번 더
  꼼꼼히 봐 주는 도구로 생각하고, 이것 하나만 믿지는 마세요.
- **몰래 정보 보내기.** 추적도, 사용 기록 수집도 없어요. 확인은 전부 내 컴퓨터
  안에서 해요. Unveil이 보여 주는 결과에서는 키 값을 가려요. 다만 쓰던 AI
  도구는 평소처럼 파일을 읽으니, 파일을 열 때 키를 볼 수도 있어요.
- **윈도우에서 터미널 영상 찍기.** 명령어로 쓰는 프로그램의 짧은 영상은 맥과
  리눅스용 녹화 도구로 만들어요. 윈도우에서는 화면을 직접 녹화하면 돼요
  (캡처 도구로 할 수 있어요). 나머지는 윈도우의 PowerShell이나 Git Bash에서
  돌아가요. WSL에서도 될 텐데, 아직 해 본 사람은 없어요. 고치자는 제안이 올라올 때마다 GitHub 클라우드의 윈도우
  서버에서 처음부터 끝까지 돌려 보지만, 집에 있는 PC로 직접 해 본 사람은 아직
  없어요. 이상한 점이 있으면 꼭 알려 주세요.

## 왜 만들었냐면

만든 사람은 뭔가를 빨리 만드는 편인데, 공개는 한 번도 해 본 적이 없었어요.
막힌 건 코드가 아니었어요. 뭐가 새어 나갈지, 라이선스는 뭘 고를지, 어떻게
올리고 어디에 알릴지. 처음 해 보는 과정 전체가 문제였어요. 비슷한 데서 멈춰
있다면, 이건 바로 그런 분을 위한 도구예요.

## 함께 만들기

어디선가 막혔거나 헷갈렸다면, 그게 가장 반가운 이야기예요.
[막힌 곳 알려 주기](https://github.com/breaktheready/unveil/issues/new?template=stuck.yml)에
편한 말로 남겨 주세요. 코드는 몰라도 돼요.

이런 것도 환영해요. Unveil이 놓친 키나 개인 정보 사례, 그리고 잘 아는
커뮤니티에 올리는 요령을 정리한 안내서요. 안내서는 코드를 몰라도 쓸 수 있어요.
자세한 건 [CONTRIBUTING.md](CONTRIBUTING.md)에 있어요.

보안 문제를 찾으셨다면 공개 이슈 대신 [SECURITY.md](SECURITY.md)를 봐 주세요.

## 라이선스

MIT
