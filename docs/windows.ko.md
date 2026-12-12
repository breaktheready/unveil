[English](windows.md) · **한국어**

# 윈도우에서 Unveil 쓰기

윈도우에서 만든 걸 공개하고 싶을 때도 맥이랑 똑같아요. AI 도구에 문장 하나를
붙여 넣으면, 나머지는 AI가 차근차근 안내해 줘요. WSL도 필요 없고, 터미널을
따로 배울 필요도 없어요.

<p align="center">
  <img src="demo/windows-howto.gif" alt="윈도우 PowerShell 창: 컴퓨터 확인, 연습 프로젝트, 확인, 고치기, 라이선스, 깨끗한 사본, 카드, 글쓰기 화면까지 한국어와 영어 자막과 함께" width="100%">
</p>

이 영상은 깃허브 클라우드의 윈도우 컴퓨터에서 찍었어요. 영상 속 단계는 AI가
나 대신 실행해 주는 것들이고, 단계마다 한국어와 영어 자막이 붙어 있어요.

## 시작하기

1. 쓰던 AI 코딩 도구(Claude Code, Codex 같은 것)를 폴더에서 열어요. 어떤
   터미널을 쓸지 물으면 PowerShell이면 돼요.
2. 이 문장을 붙여 넣어요.

   > Unveil 시작하게 도와줘.
   > github.com/breaktheready/unveil/blob/main/guides/SETUP.md 를 읽고 그대로 진행해 줘.

3. 컴퓨터에 git이나 파이썬이 없으면 AI가 설치해요. 윈도우가 "이 앱이 디바이스를
   변경할 수 있도록 허용하시겠어요?"라고 한두 번 물으면 **예**를 누르면 돼요.
   그다음에도 못 찾는다고 하면, AI 도구를 닫았다가 같은 폴더에서 다시 열고 같은
   문장을 붙여 넣어 주세요.

그러면 먼저 연습 프로젝트를 권해요. 안에 든 키는 다 가짜예요. 내가 직접 올리지
않는 한 온라인에는 아무것도 나가지 않아요.

## 윈도우에서 다른 점

- 파이썬은 `python3` 대신 `py`로 시작해요. AI도 알고 있어요.
- `.unveil` 폴더가 파일 탐색기에서 숨겨지지 않고 보여요. 그래도 공개하는 사본에는
  절대 들어가지 않아요.
- `python`을 쳤는데 마이크로소프트 스토어가 열리면, 아직 파이썬이 설치되지 않은
  거예요. 바로가기일 뿐이라서, AI가 진짜 파이썬을 설치해 줄 거예요.
- 온라인에 올릴 때는 윈도우에서도 [GitHub Desktop](https://desktop.github.com)이
  제일 쉬워요.

<details>
<summary>직접 돌려보고 싶다면</summary>

PowerShell에서:

```powershell
git clone https://github.com/breaktheready/unveil.git
py unveil/checks/practice.py ~/unveil-practice --lang ko
py unveil/checks/scan.py ~/unveil-practice --lang ko
```

한국어 윈도우라면 `--lang ko`를 빼도 알아서 우리말로 나와요.
</details>

## 아직 안 되는 것

- 선택 단계인 짧은 터미널 영상은 맥과 리눅스용 녹화 도구로 만들어요. 윈도우에서는
  화면을 직접 녹화하면 돼요. 캡처 도구로 할 수 있어요(최신 버전은
  **Windows-Shift-R**).
- 위 영상은 집에 있는 PC가 아니라 클라우드의 윈도우 서버에서 찍었어요. 새
  컴퓨터에서 winget이 묻는 것들, 처음부터 한국어로 설치한 윈도우는 아직 사람이
  직접 해 보지 못했어요. 이상한 점이 있으면
  [알려 주세요](https://github.com/breaktheready/unveil/issues).
