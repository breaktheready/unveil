[English](run-it-yourself.md) · **한국어**

# 직접 돌려보기

어떤 명령어인지 궁금하거나 터미널에서 직접 해 보고 싶은 분을 위한 글이에요. Unveil을
쓰는 데 꼭 필요하지는 않아요. 여기 있는 건 AI가 전부 대신 해 줘요. git과 파이썬 3.9
이상이 필요해요. 윈도우에서는 `python3` 대신 `py`라고 쓰면 돼요.

## 정리 전과 후 보기

지어낸 예시를 진짜로 돌려 봐요. 1분쯤 걸리고, 내 파일은 건드리지 않아요.

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
python3 unveil/checks/demo.py --lang ko
```

1. **지금 그대로.** 작은 가짜 앱을 올리려는 참이에요. Unveil이 여섯 가지를 찾아요.
   코드 속 키도 있고, 예전에 지워서 잊고 있던 키도 있어요.
2. **정리.** 키는 코드 밖으로 옮기고, 혼자 볼 메모는 빼고, 라이선스를 넣어요.
3. **정리한 뒤.** 깨끗한 사본을 다시 확인해요. 이제 나오는 게 없어요.
4. **내 차례.** 내 프로젝트에서 붙여 넣을 문장을 알려 줘요.

돌리면 이런 화면이 나와요. 터미널에서는 색도 들어가요.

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
  이 저장소를 설치해서 내 프로젝트를 공개 전에 살펴봐 줘: https://github.com/breaktheready/unveil

  직접 보고 싶다면 맨 끝에 내 폴더를 적으면 돼요. 읽기만 해요:
  python3 unveil/checks/scan.py my-project --lang ko
```

<details>
<summary>터미널에서 돌아가는 모습 보기</summary>

<a href="demo/quick-ko.svg"><img src="demo/quick-ko.svg" alt="터미널 화면: 정리 전 여섯 가지, 정리, 정리한 뒤 0개, 카드, 붙여 넣을 문장" width="100%"></a>
</details>

## 한 단계씩 해 보기

연습 프로젝트로 처음부터 끝까지 돌려 본 터미널 화면이에요. 1분쯤 걸려요.

<img src="demo/demo.svg" alt="터미널 화면: 확인에서 키를 찾고, 다 괜찮아요, 깨끗한 사본, 카드, 어디까지 했는지, 글쓰기 화면까지" width="100%">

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
저절로 빠지는 건 세지 않아요. 2MB가 넘는 파일은 열어 보지 않고, 직접 볼 수 있게
이름을 알려 줘요. 종료 코드는 그대로예요. `--deny 파일`로 빼기로 한 파일을 알려줄 수 있어요.
`--lang ko`를 붙이면 화면 글이 우리말로 나와요. 컴퓨터 언어나 윈도우 지역 설정이
한국어라면 빼도 우리말로 나와요. `--json`은 기계가 읽는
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
git -C "$HOME/unveil-practice" add LICENSE
python3 unveil/checks/publish.py ~/unveil-practice ~/receipt-buddy --deny leave-out.txt --author-name Mina --author-email mina@users.noreply.github.com --lang ko
python3 unveil/checks/card.py ~/receipt-buddy --lang ko
```

`publish.py`는 사본을 만들기 전에 한 번 더 확인하고, 키가 아직 있으면
멈춰요. `~/receipt-buddy`가 깨끗한 사본이고, 어디에도 올라가지 않아요.

## 배지 받기

깨끗한 사본에서 나온 게 하나도 없으면, README에 붙일 "Unveiled ✓" 한 줄을 만들어 줘요.
누르면 Unveil로 이어지는 배지예요.

```sh
python3 unveil/checks/card.py ~/receipt-buddy --badge --save ~/unveil-practice --lang ko
```

`--save`를 붙이면 그림을 내 프로젝트의 `docs/unveiled.svg`에 넣어서 다른 사이트에 기대지
않아요. 빼면 아무것도 쓰지 않고, 그림이 shields.io에서 오는 한 줄도 같이 보여 줘요. 나온
줄을 README에 붙이고, 그림을 `git add`로 담고, `publish.py` 명령에 `--again`을 붙여 다시
돌리면 돼요. 배지가 나오면 종료 코드 `0`, 아직 볼 게 있으면 `1`이에요. 배지는 사람들이 볼 수
있는 전부를 두고 하는 말이라, 여기서는 `.env`와 예전 버전에 있는 것도 세요.

## 푸시할 때마다 확인하기

푸시하는 프로젝트 폴더를 맨 끝에 적어요.

```sh
python3 unveil/checks/prepush.py install my-project --lang ko
python3 unveil/checks/prepush.py remove my-project --lang ko
```

`install`은 git pre-push hook을 걸어요. `.git/hooks`에 파일 하나가 생기고, 이 파일은 푸시에
실려 나가지 않아요. 나갈 커밋에 볼 것이 있으면 푸시를 멈춰요. `.env`와 예전 버전도 세요.
괜찮은 건 `scan.py` 때처럼 `.unveilignore`에 적으면 돼요. `--lang ko`로 걸면 앞으로도
우리말로 알려 줘요.

이미 pre-push hook이 있으면 아무것도 바꾸지 않아요. `--keep-mine`을 붙이면 둘 다 돌아가요.
원래 것은 `pre-push.before-unveil`로 그대로 두고, `remove`를 하면 제자리로 돌려놔요. Husky처럼
hook을 다른 곳에 두는 프로젝트(`core.hooksPath`)라면, 거기에 직접 넣을 한 줄을 알려 줘요.

hook은 지금 있는 자리의 Unveil을 불러요. 그 폴더는 지우지 마세요. 없어지면 푸시를 멈추고
그렇다고 알려 줘요. `git push --no-verify`는 확인을 한 번 건너뛰어요. 직접 봤고 정말
괜찮을 때만 쓰세요.

## 다른 스크립트

다른 스크립트는 `checks/demo.py`([정리 전과 후](#정리-전과-후-보기)), `checks/show.py`(선택형 짧은 영상), `checks/share.py`(글쓰기 화면),
`checks/where.py`(다른 날 돌아왔을 때 어디까지 했는지)예요.
AI가 따라 하는 단계별 안내는 [`guides/`](../guides/)에, 알릴 곳 안내는
[`channels/`](../channels/)에 있어요.
