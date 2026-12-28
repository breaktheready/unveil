# 디스콰이엇에 올릴 화면 만들기

등록할 때 쓸 스크린샷을 누구나 똑같이 다시 만들 수 있게 적어 둔 순서예요.
화면에 나오는 키는 전부 가짜고, 이름과 폴더 경로도 지어낸 거예요. 다른 곳에
올릴 화면도 같은 방법으로 만들면 돼요.

## 대표 이미지

`docs/demo/scene-ko.png`(1200×630)를 올려요. 움직이는 그림을 받는 자리라면
`scene-ko.gif`, 영상 자리라면 `scene-ko.mp4`예요. 왼쪽은 그대로 공개한 폴더에서
위험 여섯 개가 튀어나오는 모습, 오른쪽은 정리한 뒤 0개가 된 모습이에요.

이건 실제 화면이 아니라 이야기를 담은 그림이에요. 숫자 6과 0은 아래 화면 1에서
나오는 것과 같아요. 다시 만들려면 저장소 맨 위 폴더에서:

```sh
python3 docs/demo/scene.py --lang ko
```

아래 화면들은 그다음 장에 넣을 실제 터미널 출력이에요.

## 준비

터미널 창은 가로 130칸, 세로 55줄쯤이면 한 화면에 다 들어와요. 글자는 크게,
배경은 어둡게 하면 색이 잘 보여요. 새 폴더에서 시작해요. 프롬프트에 내 이름이나
컴퓨터 이름이 보이면, 찍기 전에 `PS1='$ '`를 입력해서 가려 주세요.

```sh
git clone --depth 1 https://github.com/breaktheready/unveil.git
```

## 화면 1. 정리 전과 후

대표 이미지 다음에 두기 좋은, 실제로 돌린 화면이에요.

```sh
clear
python3 unveil/checks/demo.py --lang ko
```

**들어가는 것:** 스크립트가 그 자리에서 만드는 가짜 앱 Receipt Buddy예요. 내용은
[`checks/practice.py`](../../checks/practice.py)에 있어요.

**나와야 하는 화면:** 색을 빼면 아래와 한 글자도 다르지 않아야 해요. 테스트가 이
부분을 실제 출력과 비교해요.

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

세로가 길면 두 장으로 나눠 찍어도 좋아요. "지금 그대로"부터 `notes.md:4` 줄까지
한 장, "정리한 뒤"부터 카드까지 한 장이요.

## 화면 2. 확인 결과와 다음에 할 일

```sh
python3 unveil/checks/practice.py unveil-practice --lang ko
clear
python3 unveil/checks/scan.py unveil-practice --lang ko --no-gitleaks
```

나와야 하는 화면은 [한국어 README](../../README.ko.md)의 "직접 돌려보고 싶다면"
안에 그대로 있어요. 위쪽 요약과 "이것부터 함께 정리해요"가 보이게 찍으면 돼요.
다 찍었으면 `unveil-practice` 폴더는 지워도 돼요.

## 화면 3. AI와 나누는 대화

이건 스크립트로 똑같이 만들 수 없어요. AI의 말이 매번 조금씩 다르니까요. 쓰던
AI 도구에 시작 문장을 붙여 넣고 연습 프로젝트로 진행한 뒤, 실제로 나온 대화를
찍어 주세요. 지어낸 대화를 진짜처럼 올리지는 말아 주세요.

## 터미널 화면을 영상이나 이미지 파일로 한 번에

`ffmpeg`와 글꼴 Noto Sans Mono CJK KR이 있으면, 저장소 맨 위 폴더에서:

```sh
python3 docs/demo/record.py --lang ko
```

화면 1이 네 장면으로 나뉘어 `docs/demo/`에 저장돼요. 영상과 GIF는 `quick-ko.mp4`와
`quick-ko.gif`, 사진은 `quick-ko-before.png`와 `quick-ko-after.png`예요.

진짜 터미널 창 모양이 좋다면 [VHS](https://github.com/charmbracelet/vhs)로
`vhs docs/demo/quick.tape`를 실행해요. 한 화면에 전부 담은 `quick-ko.png`가 생기고,
`quick-ko.gif`는 VHS가 만든 것으로 바뀌어요.

## 올리기 전에 한 번 더

- 대표 이미지를 휴대폰 크기로 줄여도 숫자 6과 0이 바로 보이나요?
- 키가 `sk-p…(44자)`처럼 앞 네 글자만 보이나요?
- 프롬프트, 창 제목, 다른 탭에 내 이름이나 회사 이름이 없나요?
- 화면 1에 "찾은 것: 6개"와 "찾은 것: 0개"가 둘 다 보이나요?
- 설명 글에 "다 잡아 준다"는 말은 없나요? 흔한 키 형식을 아는 도구이지, 전부
  찾아낸다고 장담하지는 않아요.
