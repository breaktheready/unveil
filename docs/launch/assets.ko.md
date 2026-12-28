# 런치 자산 상태와 만드는 법

2026-12-27에 코드와 대본을 견줘 정리했어요. `quick-*`는 그날 만들었고, 전/후 사진을
열어 봤어요. 나머지 영상은 첫 화면만 열어 봤고, 중간 장면은 만든 시점과 그 뒤에
바뀐 코드로 판단했어요.

| 자산 | 상태 | 할 일 |
| --- | --- | --- |
| `docs/demo/demo.gif`, `demo.mp4` | 낡음. 요약 칸, `!` `?` `✓` 표시, "다음에 할 일"이 생기기 전 녹화. 크기도 1600×760으로 지금 대본(1600×1080)과 다름 | `vhs docs/demo/demo.tape` |
| `docs/demo/windows/windows-howto.*` | 낡음. 같은 이유, 맛보기도 없음 | [윈도우 영상 다시 찍기](../demo/windows/README.ko.md) |
| `docs/demo/story/story-*.gif`, `.mp4` | 써도 됨. 터미널 화면이 아니라 이야기라서 출력 변경과 상관없음 | 다음에 만들 때 아래 두 곳 고치기 |
| `docs/img/cover*.svg` | 최신 | 없음 |
| `docs/img/social-preview.png` | 써도 됨. 카드 문구 "1 fresh start"만 지금의 "fresh history"와 다름 | 급하지 않음 |

이야기 영상에서 다음에 고칠 두 곳(`story.html`):

- "사이트에서 먼저 꺼 두세요"는 지금 안내와 조금 달라요. 이제는 "올린 적이
  있다면"이라는 조건이 붙어요.
- 카드의 한 줄 소개가 "월별 요약으로."에서 끝나요. 실제 카드는 "월별 요약으로
  바꿔 줘요."예요.

## 대표 영상 만들기 (링크드인, README 첫 화면)

`ffmpeg`와 한글 글꼴(Noto Sans CJK KR 등)이 있으면 돼요.

```sh
python3 docs/demo/film.py
```

- `film-ko.mp4`, `film-en.mp4`: 1920×1080, 30초, 소리 없음
- `film-ko.gif`, `film-en.gif`: 960×540, 계속 반복

찾은 것 여섯 가지는 `demo.py`를 그 자리에서 돌린 결과이고, 나머지는 그림이에요.
마지막 문장이 README의 시작 문장과 같은지는 테스트가 확인해요.

## 대표 장면 만들기 (디스콰이엇, 사진 한 장이 필요할 때)

`ffmpeg`와 한글 글꼴(Noto Sans CJK KR 등)이 있으면 돼요.

```sh
python3 docs/demo/scene.py
```

- `scene-ko.png`, `scene-en.png`: 1200×630, 한 장으로 다 읽히는 썸네일
- `scene-ko.gif`, `scene-en.gif`: 6초 반복. 하나에 2MB 아래가 목표
- `scene-ko.mp4`, `scene-en.mp4`: 6초, 소리 없음

실제 화면이 아니라 그림이에요. 숫자 6과 0이 `demo.py`가 찾는 수와 같은지는
테스트가 확인해요.

만든 뒤에 볼 것:

- 분홍 칩의 글자가 칩 밖으로 나가지 않았나요?
- "Unveiled" 도장이 숫자나 "공개하기" 글자를 가리지 않나요?
- 칩이나 마우스 화살표가 숫자를 가리지 않나요?
- 반복되는 순간에 화면이 튀지 않나요?

## 터미널 출력 영상, GIF, 사진 만들기 (참고용)

`ffmpeg`와 글꼴 Noto Sans Mono CJK KR이 있으면 돼요. VHS나 크로미움은 필요 없어요.

```sh
sudo apt install ffmpeg fonts-noto-cjk
python3 docs/demo/record.py
```

한국어와 영어로 네 개씩 생겨요.

- `quick-ko.mp4`, `quick-en.mp4`: 1600×1000, 30초 안팎, 소리 없음
- `quick-ko.gif`, `quick-en.gif`: 가로 1200
- `quick-ko-before.png`, `quick-en-before.png`: 정리 전, 찾은 것 6개
- `quick-ko-after.png`, `quick-en-after.png`: 정리한 뒤, 찾은 것 0개와 카드

`demo.py`를 그 자리에서 돌려서 나온 글을 한 줄도 빼지 않고 그려요. 큰 제목과
넘어가는 속도만 영상용이에요.

만든 뒤에 볼 것:

- 표의 칸이 줄마다 나란한가요?
- 글자가 오른쪽에서 잘리지 않았나요?
- `지금 그대로`, `정리한 뒤` 글씨 뒤에 색 상자가 보이나요?
- 키가 `sk-p…(44자)`처럼 가려져 있나요?

## README에 넣은 코드

두 README에 이미 넣었어요. 같은 이름으로 다시 만들면 README는 안 고쳐도 돼요.

- 첫 화면, 한 줄 소개 바로 아래: `film-en.gif`, `film-ko.gif`. 누르면 같은 이름의
  mp4가 열려요.
- "See it in 30 seconds"와 "30초 만에 보기" 끝의 접힌 칸: `quick-en.gif`,
  `quick-ko.gif`.

예전 `demo.gif`는 README 아래쪽 접힌 칸에 "예전 화면" 안내와 함께 남아 있어요.
새로 만들었으면, 두 README에서 그 안내를 지워요.
