"""What the scripts say to people, in English and Korean.

Pick the language with --lang (en or ko), or UNVEIL_LANG. With neither, a
Korean system language (LANG=ko_KR...) picks Korean; anything else is English.
For other languages the AI translates the English output, as the guides say.
"""
import os
import unicodedata

LANGS = ("en", "ko")


def pick(lang=None):
    for value in (lang, os.environ.get("UNVEIL_LANG")):
        if value:
            value = value.strip().lower()[:2]
            return value if value in LANGS else "en"
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(var)
        if value:
            return "ko" if value.lower().startswith("ko") else "en"
    return "en"


def say(lang, key, *args):
    text = WORDS.get(lang, WORDS["en"]).get(key) or WORDS["en"][key]
    return text % args if args else text


def what(lang, desc):
    """A finding's plain-words name ("OpenAI API key") in the chosen language."""
    if lang == "ko":
        return KO_WHAT.get(desc, desc)
    return desc


def pad(text, width):
    """Left-align text in a column, counting wide (Korean) letters as two."""
    shown = sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in text)
    return text + " " * max(0, width - shown)


def cut(text, width):
    out, shown = "", 0
    for c in text:
        w = 2 if unicodedata.east_asian_width(c) in ("W", "F") else 1
        if shown + w > width:
            break
        out, shown = out + c, shown + w
    return out


WORDS = {
    "en": {
        # scan.py
        "looked_history": "your files and their past versions",
        "looked_files": "your files",
        "all_clear": "All clear. I looked through %s and found nothing that looks private.",
        "all_clear_behind": "All clear. I looked through %s, and nothing that would go out looks private.",
        "count_one": "I looked through %s. One thing to look at with you.",
        "count_many": "I looked through %s. %d things to look at with you.",
        "urgent": "Please handle these first",
        "check": "Worth a quick look, often harmless",
        "behind": "Staying behind on their own, nothing to do",
        "old_version": "(only in an old version)",
        "behind_old": "Things only in an old version won't come along: the clean copy starts fresh.",
        "behind_files": "Files like .env, and any you chose to leave out, stay on your computer.",
        "behind_real": "If any of these was a real key, still turn it off.",
        "nothing_left": "Nothing has left your computer.",
        "which_fine": "Nothing has left your computer. Tell me which of these are fine.",
        "gitleaks_yes": "(Second opinion from gitleaks: yes.)",
        "gitleaks_no": "(Second opinion from gitleaks: not installed, that's fine.)",
        # card.py
        "card_head": "Here's what the world will see.",
        "card_no_line": "(no one-line introduction yet)",
        "card_files_one": "%d file",
        "card_files": "%d files",
        "card_fresh": "1 fresh start",
        "card_no_license": "no license yet",
        "card_staying": "Staying on your computer: ",
        "card_more": " and %d more",
        "card_need_title": "Your README doesn't have a title and a first sentence yet. That's the first\n"
                           "thing people read. Want help writing one before you go on?",
        "card_need_license": "There's no license yet, so others can look but can't reuse it. Want to add one?",
        "card_last": "Nothing has left your computer. When it feels right, the last step is yours.",
        # publish.py
        "pause": "Let's pause here. Before making the copy, I checked the exact files that would go\n"
                 "out, and a few need your eyes. Nothing was written.\n",
        "pause_close": "Once you've decided, fix what needs fixing, and note the harmless ones in\n"
                       ".unveilignore (see guides/review.md). Then we'll try again.",
        "dry_run": "Dry run: nothing was written.",
        "signed_as": "Signed as: %s <%s>",
        "list_saved": "File list saved to %s",
        "copy_ready": "Your clean copy is ready: %d file(s), one fresh start, at %s",
        "copy_look": "Take a moment to open it and look around. It's exactly what the world will see.",
        "copy_last": "Nothing was pushed. When it feels right, the last step is yours.",
        "push_ok": "Everything checks out. Nothing was pushed: this moment is yours.",
        "push_run": "When you're ready, run these yourself:\n",
        # share.py
        "share_head": "Your post is ready to go on %s.",
        "share_sign_in": "Sign in on the page if you aren't already.",
        "share_filled": "The %s are filled in. Read them once, in your own voice.",
        "share_no_prefill": "%s doesn't take a ready-made draft from a link, so we'll paste it.",
        "share_text": "The post text is %s. %s",
        "share_on_clipboard": "on your clipboard",
        "share_in_draft": "in the draft I showed you",
        "share_button": "When it feels right, press \"%s\". That part is yours.",
        "share_nothing": "Nothing has been posted.",
        # practice.py
        "practice_ready": "Your practice project is ready at %s",
        "practice_what": "It's a made-up app called Receipt Buddy, with a few problems hidden on purpose.",
        "practice_fake": "The keys in it are fake, so nothing real is at risk. Have fun finding them.",
        # show.py
        "show_no_folder": "I couldn't find that folder: %s",
        "show_no_file": "I couldn't open %s.",
        "show_out_inside": "I stopped here to keep you safe: the video files would land inside the clean copy. Pick a folder next to it.",
        "show_odd_path": "That folder name has a quote mark or line break in it, so I can't write a safe script for it. Try a simpler name.",
        "show_no_command": "I couldn't tell how this project is started. Tell me the command you'd type, and I'll use that (--run \"...\").",
        "show_odd_command": "That command has both kinds of quote marks in it, so I can't put it in the script safely. Try a simpler version.",
        "show_tape_exists": "There's already a video script at %s. Add --force to write a new one.",
        "show_tape_ready": "The video script is ready: %s",
        "show_tape_runs": "In the video, it types: %s",
        "show_tape_fake": "It uses made-up values for: %s. Your real ones are never used.",
        "show_tape_next": "It runs in a throwaway copy, so your clean copy stays as it is. Nothing has been recorded yet.",
        "show_check_clear": "The video script looks safe: no keys, no private addresses or paths on screen, nothing that prints your settings. Nothing has been recorded yet.",
        "show_check_found": "I read the video script before recording. %d things to change first:",
        "show_check_close": "Change these, then check again. Nothing has been recorded.",
        "show_risky_shows_env_file": "shows a .env file",
        "show_risky_prints_settings": "prints all your settings, keys too",
        "show_risky_echoes_secret": "prints a secret value",
        "show_risky_ssh_folder": "opens your SSH folder",
        "show_risky_shell_history": "shows your command history",
        "show_risky_git_log": "can show names and emails",
        "show_no_ffmpeg": "I need ffmpeg to pull pictures out of the video, and it isn't installed. You can also just watch it once yourself.",
        "show_bad_video": "I couldn't read %s as a video or picture.",
        "show_frames_saved": "Saved %d still pictures in %s.",
        "show_frames_look": "Look at each one for keys, names, emails, addresses or other tabs. Then watch the whole video once.",
        "show_watch_first": "I stopped here: watch the whole video once first. Then add --i-watched-it.",
        "show_need_video": "Which video? Add --video FILE (a .gif, .mp4 or both).",
        "show_not_copy": "I stopped here to keep you safe: %s isn't a clean copy made by publish.py.",
        "show_not_fresh": "I stopped here to keep you safe: the copy should have one fresh commit, and it has %s. Make the copy again.",
        "show_copy_changed": "I stopped here to keep you safe: the copy has changes in it. Make the copy again first.",
        "show_already_out": "This copy is already connected to GitHub, so I left it alone. You can add the video to the project yourself later.",
        "show_too_big": "%s is over 50 MB. GitHub is slow with files that big. A shorter or smaller version works better.",
        "show_video_inside": "Keep the video outside the copy, for example in the -show folder next to it.",
        "show_exists_in_copy": "The copy already has %s, so I left it alone.",
        "show_git_failed": "Something went wrong while updating the copy, so I stopped. Details: %s",
        "show_added": "Added to the clean copy: %s",
        "show_added_readme": "The README shows it right under the first lines.",
        "show_added_no_readme": "There's no README, so it's only in docs/demo/ for now.",
        "show_added_fresh": "The copy still has one fresh commit. Nothing has left your computer.",
        "show_alt": "A short video of %s at work",
        # license.py
        "lic_no_folder": "I couldn't find that folder: %s",
        "lic_has": "It already has a license: %s (%s).",
        "lic_unknown_kind": "a kind I don't recognize",
        "lic_none": "There's no license yet. Without one, people can look but aren't allowed to use or share it.",
        "lic_declared": "%s says: %s",
        "lic_no_libs": "I couldn't see installed libraries here, so I couldn't check theirs. Nothing in that limits your choice as far as I can tell.",
        "lic_libs_free": "I checked %d installed libraries. None of them limits your choice.",
        "lic_strong": "%d libraries come under the GPL family, which usually means your project has to be GPL too: %s",
        "lic_weak": "%d libraries have a lighter share-back rule (LGPL, MPL or similar). Usually fine to use, worth a look: %s",
        "lic_not_advice": "This is help with choosing, not legal advice.",
        "lic_need_pick": "Which license? Add --pick mit, apache-2.0 or gpl-3.0.",
        "lic_exists": "There's already a license in %s, so I left it alone. Add --replace if you really want to change it.",
        "lic_need_name": "Whose name goes on it? Add --name \"Your Name\" (or your GitHub name).",
        "lic_written": "Wrote LICENSE: %s.",
        "lic_written_next": "Nothing was committed and nothing has left your computer.",
    },
    "ko": {
        "looked_history": "파일과 예전 버전까지",
        "looked_files": "파일을",
        "all_clear": "다 괜찮아요. %s 살펴봤는데, 개인적인 건 보이지 않았어요.",
        "all_clear_behind": "다 괜찮아요. %s 살펴봤는데, 밖으로 나갈 것 중에 개인적인 건 없어요.",
        "count_one": "%s 살펴봤어요. 함께 볼 것이 하나 있어요.",
        "count_many": "%s 살펴봤어요. 함께 볼 것이 %d개 있어요.",
        "urgent": "이것부터 함께 정리해요",
        "check": "한 번 볼 만한 것, 대개는 괜찮아요",
        "behind": "알아서 남겨지는 것, 따로 할 일은 없어요",
        "old_version": "(예전 버전에만 있어요)",
        "behind_old": "예전 버전에만 있는 건 따라가지 않아요. 깨끗한 사본은 새 기록으로 시작해요.",
        "behind_files": ".env 같은 파일과 빼기로 한 파일은 내 컴퓨터에만 남아요.",
        "behind_real": "혹시 진짜 키였다면, 그래도 꺼 두세요.",
        "nothing_left": "아무것도 컴퓨터 밖으로 나가지 않았어요.",
        "which_fine": "아무것도 컴퓨터 밖으로 나가지 않았어요. 어떤 게 괜찮은지 알려 주세요.",
        "gitleaks_yes": "(gitleaks로 한 번 더 확인했어요.)",
        "gitleaks_no": "(gitleaks는 설치돼 있지 않아요. 괜찮아요.)",
        "card_head": "세상이 보게 될 모습이에요.",
        "card_no_line": "(아직 한 줄 소개가 없어요)",
        "card_files_one": "파일 %d개",
        "card_files": "파일 %d개",
        "card_fresh": "새 기록으로 시작",
        "card_no_license": "아직 라이선스 없음",
        "card_staying": "내 컴퓨터에 남는 것: ",
        "card_more": " 외 %d개",
        "card_need_title": "README에 아직 제목과 첫 문장이 없어요. 사람들이 가장 먼저 읽는 곳이에요.\n"
                           "넘어가기 전에 같이 써 볼까요?",
        "card_need_license": "아직 라이선스가 없어서, 다른 사람이 볼 수는 있어도 가져다 쓸 수는 없어요. 하나 추가할까요?",
        "card_last": "아무것도 컴퓨터 밖으로 나가지 않았어요. 마음이 정해지면, 마지막 한 걸음은 당신 몫으로 남겨 둘게요.",
        "pause": "잠깐 멈출게요. 사본을 만들기 전에 실제로 나갈 파일만 다시 살펴봤는데,\n"
                 "같이 볼 게 있어요. 아무것도 만들지 않았어요.\n",
        "pause_close": "정하고 나면, 고칠 건 고치고 괜찮은 건 .unveilignore에 적어 두면 돼요\n"
                       "(guides/review.md 참고). 그다음에 다시 해 봐요.",
        "dry_run": "미리 보기만 했어요. 아무것도 만들지 않았어요.",
        "signed_as": "이름: %s <%s>",
        "list_saved": "파일 목록은 여기 저장했어요: %s",
        "copy_ready": "깨끗한 사본이 준비됐어요. 파일 %d개, 새 기록으로 시작해요. 위치: %s",
        "copy_look": "잠깐 열어서 둘러보세요. 세상이 보게 될 그대로예요.",
        "copy_last": "아무것도 올리지 않았어요. 마음이 정해지면, 마지막 한 걸음은 당신 몫으로 남겨 둘게요.",
        "push_ok": "모두 확인했어요. 아무것도 올리지 않았어요. 이 순간은 당신 몫이에요.",
        "push_run": "준비되면 아래 명령을 직접 실행해 주세요:\n",
        "share_head": "%s에 올릴 글이 준비됐어요.",
        "share_sign_in": "아직 로그인 전이라면 그 페이지에서 로그인해 주세요.",
        "share_filled": "%s까지 채워 뒀어요. 내 말투인지 한 번 읽어 보세요.",
        "share_no_prefill": "%s는 링크로 초안을 받지 않아서, 직접 붙여 넣을 거예요.",
        "share_text": "글 본문은 %s. %s",
        "share_on_clipboard": "클립보드에 담아 뒀어요",
        "share_in_draft": "보여 드린 초안 그대로예요",
        "share_button": "마음이 정해지면 \"%s\" 버튼을 눌러 주세요. 그 버튼은 당신 몫이에요.",
        "share_nothing": "아직 아무것도 올리지 않았어요.",
        "practice_ready": "연습 프로젝트를 만들었어요: %s",
        "practice_what": "Receipt Buddy라는 가짜 앱이에요. 문제 몇 개를 일부러 숨겨 뒀어요.",
        "practice_fake": "안에 든 키는 모두 가짜라 위험한 건 없어요. 즐겁게 찾아보세요.",
        "show_no_folder": "그 폴더를 찾지 못했어요: %s",
        "show_no_file": "%s 파일을 열지 못했어요.",
        "show_out_inside": "안전하게 멈췄어요. 영상 파일이 깨끗한 사본 안에 생기게 돼요. 사본 옆 폴더를 골라 주세요.",
        "show_odd_path": "폴더 이름에 따옴표나 줄바꿈이 있어서 안전한 대본을 쓸 수 없어요. 더 간단한 이름으로 해 볼까요?",
        "show_no_command": "이 프로그램을 어떻게 시작하는지 찾지 못했어요. 평소 입력하는 명령을 알려 주시면 그걸로 할게요(--run \"...\").",
        "show_odd_command": "명령에 두 종류의 따옴표가 다 있어서 대본에 안전하게 넣을 수 없어요. 더 간단하게 바꿔 볼까요?",
        "show_tape_exists": "%s에 영상 대본이 이미 있어요. 새로 쓰려면 --force를 붙여 주세요.",
        "show_tape_ready": "영상 대본을 만들었어요: %s",
        "show_tape_runs": "영상에서 입력할 명령: %s",
        "show_tape_fake": "%s 값은 지어낸 값으로 넣었어요. 진짜 값은 쓰지 않아요.",
        "show_tape_next": "버려도 되는 임시 사본에서 돌아가서, 깨끗한 사본은 그대로예요. 아직 아무것도 녹화하지 않았어요.",
        "show_check_clear": "영상 대본은 안전해 보여요. 화면에 키나 내부 주소, 개인 경로가 나오지 않고, 설정값을 출력하는 명령도 없어요. 아직 아무것도 녹화하지 않았어요.",
        "show_check_found": "녹화 전에 영상 대본을 읽어 봤어요. 먼저 바꿀 것이 %d개 있어요.",
        "show_check_close": "이것만 바꾸고 다시 확인해요. 아직 아무것도 녹화하지 않았어요.",
        "show_risky_shows_env_file": ".env 파일을 화면에 보여 줘요",
        "show_risky_prints_settings": "키까지 포함한 설정값을 전부 출력해요",
        "show_risky_echoes_secret": "비밀값을 출력해요",
        "show_risky_ssh_folder": "SSH 폴더를 열어요",
        "show_risky_shell_history": "명령 기록을 보여 줘요",
        "show_risky_git_log": "이름과 이메일이 보일 수 있어요",
        "show_no_ffmpeg": "영상에서 사진을 뽑으려면 ffmpeg가 필요한데, 설치돼 있지 않아요. 영상을 한 번 직접 봐도 괜찮아요.",
        "show_bad_video": "%s 파일을 영상이나 사진으로 읽지 못했어요.",
        "show_frames_saved": "정지 화면 %d장을 %s에 저장했어요.",
        "show_frames_look": "한 장씩 보면서 키, 이름, 이메일, 주소, 다른 탭이 보이지 않는지 확인해요. 그다음 영상을 처음부터 끝까지 한 번 봐요.",
        "show_watch_first": "여기서 멈췄어요. 먼저 영상을 처음부터 끝까지 한 번 봐 주세요. 그다음 --i-watched-it을 붙여요.",
        "show_need_video": "어떤 영상인가요? --video 파일 을 붙여 주세요(.gif나 .mp4, 둘 다도 돼요).",
        "show_not_copy": "안전하게 멈췄어요. %s는 publish.py로 만든 깨끗한 사본이 아니에요.",
        "show_not_fresh": "안전하게 멈췄어요. 사본에는 새 기록이 하나만 있어야 하는데, %s개가 있어요. 사본을 다시 만들어요.",
        "show_copy_changed": "안전하게 멈췄어요. 사본 안에 바뀐 내용이 있어요. 사본을 먼저 다시 만들어요.",
        "show_already_out": "이 사본은 이미 GitHub과 이어져 있어서 손대지 않았어요. 영상은 나중에 직접 프로젝트에 넣으면 돼요.",
        "show_too_big": "%s 파일이 50MB를 넘어요. GitHub에서 느려지니 더 짧거나 작은 버전이 좋아요.",
        "show_video_inside": "영상은 사본 바깥에 두세요. 예를 들면 사본 옆의 -show 폴더요.",
        "show_exists_in_copy": "사본에 이미 %s가 있어서 손대지 않았어요.",
        "show_git_failed": "사본을 고치다가 문제가 생겨서 멈췄어요. 자세한 내용: %s",
        "show_added": "깨끗한 사본에 넣었어요: %s",
        "show_added_readme": "README 첫 문단 바로 아래에 영상이 보여요.",
        "show_added_no_readme": "README가 없어서 지금은 docs/demo/ 폴더에만 있어요.",
        "show_added_fresh": "사본은 여전히 새 기록 하나예요. 아무것도 밖으로 나가지 않았어요.",
        "show_alt": "%s 짧은 소개 영상",
        "lic_no_folder": "그 폴더를 찾지 못했어요: %s",
        "lic_has": "이미 라이선스가 있어요: %s (%s).",
        "lic_unknown_kind": "제가 모르는 종류",
        "lic_none": "아직 라이선스가 없어요. 없으면 사람들이 구경은 해도 가져다 쓰거나 나눌 수는 없어요.",
        "lic_declared": "%s에는 이렇게 적혀 있어요: %s",
        "lic_no_libs": "설치된 라이브러리가 보이지 않아서 그쪽 라이선스는 확인하지 못했어요. 제가 본 범위에서는 고르는 데 걸리는 게 없어요.",
        "lic_libs_free": "설치된 라이브러리 %d개를 확인했어요. 고르는 데 걸리는 건 없어요.",
        "lic_strong": "GPL 계열 라이브러리가 %d개 있어요. 보통 내 프로젝트도 GPL이어야 해요: %s",
        "lic_weak": "공유 조건이 가벼운 라이브러리가 %d개 있어요(LGPL, MPL 같은 것). 대개 써도 괜찮지만 한 번 볼 만해요: %s",
        "lic_not_advice": "고르는 걸 돕는 안내이고, 법률 조언은 아니에요.",
        "lic_need_pick": "어떤 라이선스로 할까요? --pick mit, apache-2.0, gpl-3.0 중 하나를 붙여 주세요.",
        "lic_exists": "%s에 이미 라이선스가 있어서 손대지 않았어요. 정말 바꾸려면 --replace를 붙여 주세요.",
        "lic_need_name": "누구 이름을 넣을까요? --name \"내 이름\"을 붙여 주세요(GitHub 이름도 괜찮아요).",
        "lic_written": "LICENSE 파일을 만들었어요: %s.",
        "lic_written_next": "아직 커밋하지 않았고, 아무것도 밖으로 나가지 않았어요.",
    },
}

KO_WHAT = {
    "private key": "개인 키",
    "AWS access key": "AWS 접근 키",
    "GitHub token": "GitHub 토큰",
    "Anthropic API key": "Anthropic API 키",
    "OpenAI API key": "OpenAI API 키",
    "Google API key": "Google API 키",
    "Slack token": "Slack 토큰",
    "Stripe live key": "Stripe 실결제 키",
    "Telegram bot token": "텔레그램 봇 토큰",
    "JSON web token": "JSON 웹 토큰",
    "password inside a web address": "웹 주소 안의 비밀번호",
    "password or secret in the code": "코드에 적힌 비밀번호나 비밀값",
    "private network address": "내부 네트워크 주소",
    "folder path with your username": "사용자 이름이 보이는 폴더 경로",
    "email address": "이메일 주소",
    "photo with GPS location": "위치 정보가 담긴 사진",
    "environment file": "환경 설정 파일",
    "key or certificate": "키나 인증서",
    "key file": "키 파일",
    "key bundle": "키 묶음",
    "SSH private key": "SSH 개인 키",
    "credentials file": "로그인 정보 파일",
    "cloud service account": "클라우드 서비스 계정",
    "npm config (may hold a token)": "npm 설정(토큰이 있을 수 있어요)",
    "PyPI config (may hold a token)": "PyPI 설정(토큰이 있을 수 있어요)",
    "database file": "데이터베이스 파일",
    "login file": "로그인 파일",
}
