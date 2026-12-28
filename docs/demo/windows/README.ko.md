# 윈도우 영상 다시 찍기

**지금 있는 `windows-howto.gif`와 `windows-howto.mp4`는 예전 화면이에요.** 확인
결과에 요약 칸과 "이제 이렇게 하면 돼요"가 생기기 전에 찍었고, 맛보기(`demo.py`)도
나오지 않아요. 순서와 안전 장치는 그대로라 틀린 안내는 아니지만, 새로 찍으면
바꿔 주세요.

## 방법 1. GitHub Actions로 (권해요)

[`windows-journey.yml`](../../../.github/workflows/windows-journey.yml)이 GitHub의
윈도우 컴퓨터에서 [`windows-journey.ps1`](../../../.github/windows-journey.ps1)을
돌리면서 화면을 녹화해요. 영상은 실행 결과에 `windows-journey`라는 이름으로 14일
동안 남아요. 저장소에 저절로 들어오지는 않아서, 받아서 바꿔 넣어야 해요. 맛보기
장면은 대본에 이미 넣어 뒀어요.

풀 리퀘스트를 열면 저절로 돌아요. 직접 돌리려면 브랜치를 먼저 올린 뒤에:

```sh
gh workflow run windows-journey.yml --ref claude/launch-wow
gh run list --workflow windows-journey.yml --branch claude/launch-wow --limit 1
```

끝나면 목록에 나온 번호를 넣어서 받아요.

```sh
gh run download 실행번호 --name windows-journey --dir /tmp/unveil-win
```

받은 폴더에서 볼 것:

| 파일 | 쓰임 |
| --- | --- |
| `windows-howto.mp4`, `windows-howto.gif` | 저장소에 넣을 영상 |
| `frames/windows-howto-*.png` | 10초마다 한 장. 빠르게 훑어볼 때 |
| `journey-tour.log` | 화면에 나온 글 전체 |

## 방법 2. 내 윈도우 PC에서

집 PC에서 찍으면 "진짜 PC에서도 되는지"까지 같이 확인돼요. 아직 아무도 안 해 본
일이에요.

찍기 전에:

- 새 폴더(예: `C:\unveil-video`)에서 시작해요. 사용자 이름이 든 경로가 안 보여요.
- 알림을 끄고(방해 금지), 다른 창과 탭을 닫아요.
- Windows Terminal, 글자 크기 16, 가로 130칸에 세로 45줄쯤으로 맞춰요.
- `function prompt { "PS> " }`를 입력해서 프롬프트를 짧게 해요.
- 녹화는 캡처 도구로 해요(**Windows-Shift-R**).

```powershell
mkdir C:\unveil-video; cd C:\unveil-video
git clone --depth 1 https://github.com/breaktheready/unveil.git
```

### 짧은 것: 링크드인용, 30초쯤

| 장면 | 입력 | 보여야 하는 것 | 머무는 시간 |
| --- | --- | --- | --- |
| 1 | `cls` | 빈 창과 짧은 프롬프트 | 1초 |
| 2 | `py unveil/checks/demo.py --lang ko` | 천천히 입력하는 모습 | 3초 |
| 3 | 위로 스크롤 | "지금 그대로", 찾은 것: 6개 | 7초 |
| 4 | 아래로 | "정리"의 ✓ 네 줄 | 5초 |
| 5 | 아래로 | "정리한 뒤", 찾은 것: 0개, 카드 | 7초 |
| 6 | 맨 아래 | "이제 내 프로젝트 차례예요" | 5초 |

### 긴 것: 지금 `windows-howto`를 바꿀 영상, 2분 남짓

자막까지 대본이 알아서 보여 줘요. 녹화를 켜고 한 줄만 실행하면 돼요.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File unveil\.github\windows-journey.ps1 -Kit C:\unveil-video\unveil -Branch main -Lang ko -Tour -Pause 3 -Work C:\unveil-video\work
```

나오는 순서: 컴퓨터 확인, Unveil 가져오기, 맛보기, 연습 프로젝트, 확인, 고치기,
라이선스, 사본 미리 보기, 깨끗한 사본, 앱 실행, 카드, GitHub Desktop 안내, 알릴 글.
마지막에 초록색 "끝."이 나와야 해요. 이 대본은 클립보드에 연습용 글을 넣어요.
맛보기는 새 대본이 `main`에 합쳐진 뒤에 나와요.

캡처 도구는 mp4만 만들어요. GIF는 ffmpeg가 있는 곳에서:

```sh
ffmpeg -i windows-howto.mp4 -vf "fps=5,scale=900:-1:flags=lanczos,split[x][y];[x]palettegen=max_colors=64[p];[y][p]paletteuse" windows-howto.gif
```

## 바꿔 넣기

1. 영상을 처음부터 끝까지 한 번 봐요. 키는 앞 네 글자만 보이고, 내 이름, 이메일,
   다른 창은 안 보여야 해요.
2. 저장소 맨 위 폴더에서 같은 이름으로 덮어써요.

   ```sh
   cp /tmp/unveil-win/windows-howto.mp4 /tmp/unveil-win/windows-howto.gif docs/demo/windows/
   ```

3. "예전 화면" 안내를 지워요: `README.md`, `README.ko.md`, `docs/windows.md`,
   `docs/windows.ko.md`, 그리고 이 문서 맨 위.
4. 영상 길이가 2분에서 많이 달라졌으면 같은 네 문서의 "2분", "2 minutes",
   "two-minute"도 고쳐요.
