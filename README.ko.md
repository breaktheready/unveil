<p align="center">
  <a href="./README.md"><img alt="English" src="https://img.shields.io/badge/English-d9d9d9"></a>
  <a href="./README.ko.md"><img alt="한국어" src="https://img.shields.io/badge/한국어-d9d9d9"></a>
</p>

<p align="center">
  <img src="docs/img/cover.svg" alt="Unveil: 내 책상에서 세상으로, 한 걸음씩 조심스럽게" width="100%">
</p>

<p align="center">
  <a href="#이런-느낌이에요">이런 느낌이에요</a> ·
  <a href="#시작하기">시작하기</a> ·
  <a href="#하지-않는-것">하지 않는 것</a> ·
  <a href="CONTRIBUTING.md">함께 만들기</a>
</p>

<p align="center">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue">
  <img alt="Status: early" src="https://img.shields.io/badge/status-early-orange">
</p>

<p align="center">
  <a href="docs/demo/story/story-ko.mp4"><img src="docs/demo/story/story-ko.gif" alt="37초 이야기: 공개하기 전의 걱정, AI와 차분한 확인, 카드, 그리고 내 몫으로 남은 마지막 한 걸음" width="720"></a>
  <br><sub>37초예요. 누르면 소리 있는 영상이 열려요.</sub>
</p>

뭔가를 만들었어요. 주말 몇 번을 들였을 수도 있고, AI가 절반쯤 대신 쳐줬을
수도 있어요. 잘 돌아가고, 이제 다른 사람들한테도 보여주고 싶어요.

그런데 그때부터 걱정이 시작돼요. 어딘가에 비밀번호가 남아 있진 않을까?
내 이름이나 회사 이름은? 소개 페이지엔 뭘 써야 하지? 이런 건 어디에
올리는 거고, 어떻게 해야 어색하지 않을까?

Unveil은 쓰던 AI 도구 옆에서 이 과정을 같이 걸어줘요. 평소처럼
말하면 돼요. 확인하고, 설명하고, 내 컴퓨터 밖으로 뭔가 나가기 전에는 꼭
먼저 물어봐요.

시작은 AI 도구에 문장 하나를 붙여 넣는 것뿐이에요. 설치도 그게 전부예요:
[시작하기](#시작하기).

## 이런 느낌이에요

평소 쓰는 AI 도구를 내 프로젝트에서 열고 이렇게 말해요.

> Unveil(github.com/breaktheready/unveil)로 이
> 프로젝트 공개하기 전에 확인해줘.

그러면 대략 이렇게 흘러가요.

> **AI:** 예전 버전까지 전부 살펴봤어요. 공개하기 전에 볼 게 세 가지예요.
>
> 1. ⚠️ `src/config.py`에 OpenAI 키가 있어요. OpenAI 사이트에서 먼저 키를
>    꺼 주세요. 한 번 온라인에 올라간 키는 여기서 지워도 소용없어요.
> 2. AWS 키는 예전에 지웠지만 프로젝트 기록에는 남아 있어요. 공개용 사본은
>    기록을 새로 시작하니까 따라가지 않아요.
> 3. `notes.md`에 집 서버 주소가 적혀 있어요. 아마 괜찮겠지만, 정말 그런가요?
>
> 아직 아무것도 올리지 않았어요. 괜찮은 걸 알려주시면 이어서 할게요.

(예시 대화예요. 우리말로 말을 걸면 화면 글도 우리말로 나와요.)

내 말로 답하면 돼요. 정리가 끝나면 깨끗한 사본을 만들고, 세상에 보일
모습을 보여줘요. 아래는 실제 화면이에요.

```text
세상이 보게 될 모습이에요.

  Receipt Buddy
  Turns a folder of receipts into a tidy monthly summary.

  파일 4개 · 새 기록으로 시작 · MIT 라이선스
  내 컴퓨터에 남는 것: .env, notes.md

아무것도 컴퓨터 밖으로 나가지 않았어요. 마음이 정해지면, 마지막 한 걸음은 당신 몫으로 남겨 둘게요.
```

온라인에 올리는 건 내가 직접 해요. 그다음엔 인사하는 걸 도와줘요. 내
프로젝트에 맞는 곳 한두 군데와, 그곳 분위기에 맞춘 첫 글이요. 그 사이트의
글쓰기 화면을 초안이 준비된 채로 열어 줘요. 로그인하고, 한 번 더 읽고,
버튼은 내가 눌러요.

이게 전부예요. git이나 라이선스, 보안 용어를 먼저 공부하지 않아도 돼요.
기억하는 건 Unveil이 하고, 결정은 내가 해요.

## 세 걸음, 내 속도대로

**1. 확인** 키, 비밀번호, 내부 주소, 내 컴퓨터 폴더 경로, 사진 위치,
그리고 고객 이름처럼 사람만 알아챌 수 있는 것까지 찾아요. 예전 버전까지요.
라이선스가 아직 없으면 쉬운 질문 두 개로 맞는 걸 골라 줘요.

**2. 깨끗한 사본** 내가 고른 파일만 담고 기록을 새로 시작한 사본을 따로
만들고, 위의 카드를 보여줘요. 원래 프로젝트는 건드리지 않아요. 내가
말하기 전에는 아무것도 올라가지 않고, 마지막 버튼은 내가 눌러요.

원하면, 올리기 전에 프로젝트가 움직이는 짧은 영상도 제안해요. 지어낸
값으로 만들고, 내가 먼저 보고 정해요. 안 만들어도 괜찮아요.

**3. 알리기** 내 프로젝트가 잘 맞을 곳(Show HN, Reddit, Product Hunt,
GeekNews, 디스콰이엇)을 골라주고, 그곳 분위기에 맞게 첫 글 초안을 써주고,
그곳 규칙도 알려줘요. 글쓰기 화면까지 열어 주고, 올리는 건 내가 직접 해요.

## 시작하기

AI 코딩 도구(Claude Code, Codex 같은 것)를 열고 이 문장을 붙여 넣으세요.

> Unveil 시작하게 도와줘.
> github.com/breaktheready/unveil/blob/main/guides/SETUP.md 를 읽고 그대로 진행해 줘.

설치는 이게 전부예요. AI가 컴퓨터를 살펴보고, 없는 건 챙기고, Unveil을
받아 와요. 내 손이 필요할 땐 쉬운 말로 알려줘요. 맥에 애플 개발자 도구가
없다면 작은 창에서 **설치** 버튼 한 번, 10분쯤이에요. 도구가 명령마다
허락을 물을 수 있는데, 나를 지켜 주는 거예요.

그다음엔 연습 프로젝트부터 권해요. 일부러 문제 몇 개를 숨겨 둔 작은 가짜
앱이고, 안에 든 키도 가짜예요. 카드가 나올 때까지 가 보세요. 내가 직접
올리지 않는 한 아무것도 온라인에 나가지 않아요.

내 프로젝트로 할 준비가 되면, 그 폴더에서 AI 도구를 열고 같은 문장을
붙여 넣으면 돼요.

**필요한 것:** AI 코딩 도구, 맥이나 리눅스 컴퓨터(윈도우는 WSL 안에서),
그리고 온라인에 올리는 순간에 쓸 무료 GitHub 계정.

<details>
<summary>직접 돌려보고 싶다면</summary>

터미널에서 본 전체 과정이에요. 연습 프로젝트로 50초.

<img src="docs/demo/demo.gif" alt="터미널 화면: 확인에서 키를 찾고, 다 괜찮아요, 깨끗한 사본, 카드, 글쓰기 화면까지" width="100%">

```sh
git clone https://github.com/breaktheready/unveil.git
python3 unveil/checks/practice.py ~/unveil-practice
python3 unveil/checks/scan.py ~/unveil-practice --lang ko
```

```text
파일과 예전 버전까지 살펴봤어요. 함께 볼 것이 3개 있어요.

이것부터 함께 정리해요
  OpenAI API 키                    src/config.py:2              sk-p…(44 chars)  [openai-key]

한 번 볼 만한 것, 대개는 괜찮아요
  내부 네트워크 주소               notes.md:3                   192.168.0.12  [private-ip]
  사용자 이름이 보이는 폴더 경로   notes.md:4                   /Users/mina/  [home-path]

알아서 남겨지는 것, 따로 할 일은 없어요
  환경 설정 파일                   .env                         .env  [risky-file]
  OpenAI API 키                    .env:1                       sk-p…(44 chars)  [openai-key]
  AWS 접근 키                      aws.txt                      AKIA…(20 chars)  (예전 버전에만 있어요)  [aws-access-key]

예전 버전에만 있는 건 따라가지 않아요. 깨끗한 사본은 새 기록으로 시작해요.
.env 같은 파일과 빼기로 한 파일은 내 컴퓨터에만 남아요.
혹시 진짜 키였다면, 그래도 꺼 두세요.

아무것도 컴퓨터 밖으로 나가지 않았어요. 어떤 게 괜찮은지 알려 주세요.
(gitleaks는 설치돼 있지 않아요. 괜찮아요.)
```

키 값은 가려서 보여주니 결과를 AI 채팅에 붙여 넣어도 괜찮아요. 내가 할
일이 없으면 종료 코드 `0`, 있으면 `1`이에요. `.env`나 예전 버전에만 있는 키처럼
알아서 남겨지는 건 세지 않아요. `--deny 파일`로 빼기로 한 파일을 알려줄 수 있어요.
`--lang ko`를 붙이면 화면 글이 우리말로 나와요. `--json`은 기계가 읽는
형식, `--no-history`는 예전 커밋을 건너뛰어요.
[gitleaks](https://github.com/gitleaks/gitleaks)가 깔려 있으면 같이 써요.

다른 스크립트는 `checks/publish.py`(깨끗한 사본), `checks/card.py`(카드), `checks/license.py`(라이선스 고르기),
`checks/show.py`(선택형 짧은 영상), `checks/share.py`(글쓰기 화면)예요.
AI가 따라 하는 단계별 안내는 [`guides/`](guides/)에, 알릴 곳 안내는
[`channels/`](channels/)에 있어요.
</details>

## 하지 않는 것

- **대신 글 올리기.** 지금도, 앞으로도 안 해요. 커뮤니티는 금방 알아채고,
  거기 걸리는 건 내 이름이에요.
- **전부 잡았다고 장담하기.** 기본 규칙은 흔한 키 형식만 알아요. 꼼꼼한
  두 번째 눈으로 써 주세요. 유일한 눈으로는 말고요.
- **몰래 정보 보내기.** 추적도, 사용 기록 수집도 없어요. 확인은 내 컴퓨터
  안에서만 해요.
- **윈도우.** 아직 맥에서만 써 봤어요.

## 왜 만들었냐면

이걸 시작한 사람은 뭔가를 빨리 만드는 편인데, 공개는 한 번도 해본 적이
없었어요. 어려운 건 코드가 아니었어요. 뭐가 새어 나갈지 모르는 것, 어떻게
보여줘야 할지 모르는 것이었어요. 비슷한 마음이라면, 이건 그런 분을 위한
거예요.

## 함께 만들기

지금 가장 반가운 건 두 가지예요. 확인에서 놓친 사례, 그리고 잘 아는 공유
장소의 안내서예요. 두 번째는 코드를 몰라도 돼요.
[CONTRIBUTING.md](CONTRIBUTING.md)를 봐 주세요.

보안 문제를 찾으셨다면 공개 이슈 대신 [SECURITY.md](SECURITY.md)를 봐 주세요.

## 라이선스

MIT
