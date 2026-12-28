# The whole Unveil journey on a real Windows computer, the way a person's AI
# tool would walk it: check the computer, bring Unveil in, practice project,
# check, fix, license, clean copy, card, GitHub Desktop steps, share page,
# video script. Everything stays on this computer; the keys are the practice
# project's fake ones. Used by .github/workflows/windows-journey.yml.
#
# Saved as UTF-8 with a BOM, so Windows PowerShell 5.1 reads the Korean
# captions correctly. -Tour makes the readable how-to version: slower, with
# captions in Korean and English, and without the test-only checks.
param(
    [string]$Kit,               # a folder holding the Unveil repository
    [string]$Branch = "main",
    [string]$Lang = "en",       # "auto": pass no --lang, and let the kit pick from Windows
    [string]$Work = "$env:TEMP\unveil-journey",
    [int]$Pause = 2,            # seconds between steps, so a video can be followed
    [string]$Log = "",          # also save everything shown to this file
    [switch]$Tour,              # the how-to video: captions, slower, no test-only steps
    [switch]$ExpectKorean,      # with -Lang auto: Windows is set up in Korean, so expect Korean
    [switch]$NoUtf8Fix          # leave out the line START.md gives, to show what it fixes
)

# Not "Stop": Windows PowerShell 5.1 would treat git's normal progress lines on
# stderr as errors. Each step checks its own result instead.
$ErrorActionPreference = "Continue"
# Windows PowerShell reads a program's output in the old console code page.
# The scripts write UTF-8, so say so, as guides/START.md tells the AI to.
if (-not $NoUtf8Fix) { [Console]::OutputEncoding = [Text.Encoding]::UTF8 }
if ($Log) { Start-Transcript -Path $Log -Force | Out-Null }
$failures = @()
$n = 0

# A step's caption: Korean first, then English.
function Title($en, $ko = "", $note = "") {
    $script:n++
    Write-Host ""
    if ($Tour) {
        Write-Host ("  {0}. {1}" -f $script:n, $ko) -ForegroundColor Cyan
        Write-Host ("     {0}" -f $en) -ForegroundColor DarkCyan
        if ($note) { Write-Host ("     " + $note) -ForegroundColor Gray }
    } else {
        Write-Host ("== {0}. {1}" -f $script:n, $en) -ForegroundColor Cyan
    }
    Start-Sleep -Seconds $Pause
}

# A plain-words line in the tour, about what just happened.
function Say($ko, $en) {
    if (-not $Tour) { return }
    Write-Host ""
    Write-Host ("  -> " + $ko) -ForegroundColor White
    Write-Host ("     " + $en) -ForegroundColor Gray
    Start-Sleep -Seconds $Pause
}

function Check($ok, $what) {
    if ($ok) {
        if (-not $Tour) { Write-Host ("   [ok] " + $what) -ForegroundColor Green }
    } else {
        Write-Host ("   [FAILED] " + $what) -ForegroundColor Red; $script:failures += $what
    }
}

# Runs a program (never a function of this script), shows its output,
# returns the output text and keeps the exit code.
function Run([string]$exe, [string[]]$rest) {
    $prompt = if ($Tour) { "  > " } else { "PS> " }
    Write-Host ($prompt + $exe + " " + ($rest -join " ")) -ForegroundColor DarkYellow
    $app = Get-Command $exe -CommandType Application | Select-Object -First 1
    $out = & $app.Source @rest 2>&1 | ForEach-Object { "$_" }
    $script:code = $LASTEXITCODE
    $out | ForEach-Object { Write-Host $_ }
    if ($Tour) { Start-Sleep -Seconds $Pause }  # time to read what it said
    return ($out -join "`n")
}

$ko = ($Lang -eq "ko")
Write-Host ("Unveil on Windows, start to finish ({0})" -f $Lang) -ForegroundColor White
Write-Host ("Windows: " + [Environment]::OSVersion.VersionString)
Write-Host ("PowerShell: " + $PSVersionTable.PSVersion)

# ---------------------------------------------------------------- SETUP
Title "Check the computer (guides/SETUP.md step 2)" "컴퓨터 확인하기" "Your AI checks for git and Python. Nothing to do if they are there."
Check ($env:OS -eq "Windows_NT") "PowerShell says this is Windows (`$env:OS = $env:OS)"
$null = Run "git" @("--version")
Check ($code -eq 0) "git is there"
$python = $null
foreach ($candidate in @("py", "python", "python3")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) {
        $ver = if ($candidate -eq "py") { @("-3", "--version") } else { @("--version") }
        $v = Run $candidate $ver
        if ($code -eq 0 -and $v -match "Python 3\.(\d+)") {
            if ([int]$Matches[1] -ge 9) { $python = $candidate; break }
        }
    }
}
Check ($python -ne $null) "Python 3.9 or newer starts with: $python"
if (Get-Command winget -ErrorAction SilentlyContinue) {
    $null = Run "winget" @("--version")
} else {
    Write-Host "   winget isn't on this computer (fine: Python and git are already here)"
}
Say "git과 파이썬이 이미 있어요. 없으면 AI가 winget으로 설치하고, 나는 [예]만 누르면 돼요." `
    "git and Python are here. If not, your AI installs them with winget; you press Yes."
[string[]]$py = @()
if ($python -eq "py") { $py = @("-3") }  # py picks Python 3 with -3
function Kit([string[]]$rest) {
    if ($Lang -eq "auto") {
        # Drop "--lang auto" so the kit picks the language itself, as it does for a person.
        $kept = @(); for ($i = 0; $i -lt $rest.Count; $i++) {
            if ($rest[$i] -eq "--lang" -and $rest[$i + 1] -eq "auto") { $i++; continue }
            $kept += $rest[$i]
        }
        $rest = $kept
    }
    return Run $python (@($py) + @($rest))
}

# ---------------------------------------------------------------- bring Unveil in
Title "Bring Unveil in (SETUP.md step 5)" "Unveil 가져오기" "It goes in a .unveil folder inside your project and never gets shared."
if (Test-Path $Work) { Remove-Item -Recurse -Force $Work -ErrorAction Stop }
New-Item -ItemType Directory -Path "$Work\unveil-try" | Out-Null
Set-Location "$Work\unveil-try"
$null = Run "git" @("clone", "-q", "--branch", $Branch, $Kit, ".unveil")
Check (Test-Path ".unveil\checks\scan.py") "Unveil is in .unveil"

# ---------------------------------------------------------------- the quick look
Title "A quick look first (demo.py)" "먼저 맛보기" "Before and after on one screen, with a made-up app and fake keys."
$look = Kit @(".unveil\checks\demo.py", "--lang", $Lang)
Check ($code -eq 0) "the quick look ends with a clean copy"
Check ($look -match "Receipt Buddy" -and $look -notmatch "PRACTICEonly") "it shows the card, and no key value"

# ---------------------------------------------------------------- practice
Title "Make the practice project (fake keys only)" "연습 프로젝트 만들기" "A tiny made-up app with a few problems hidden on purpose. The keys are fake."
$made = Kit @(".unveil\checks\practice.py", "unveil-practice", "--lang", $Lang)
Check ($code -eq 0) "practice project made"
if ($Lang -eq "ko" -or $ExpectKorean) { Check ($made -match "[\uAC00-\uD7A3]") "Korean output reads as Korean letters" }

Title "Check it (guides/review.md)" "공개해도 되는지 확인하기" "Looks through the files and their old versions for keys and private things."
$report = Kit @(".unveil\checks\scan.py", "unveil-practice", "--no-gitleaks", "--lang", $Lang)
Check ($code -eq 1) "the check found something to look at (exit 1)"
Check ($report -match "openai-key") "found the planted OpenAI key in src/config.py"
Check ($report -match "private-ip") "found the private network address"
Check ($report -match "home-path") "found the folder path with a username"
Check ($report -notmatch "PRACTICEonly") "the key value itself is masked"
Say "찾았어요: 코드 속 키 하나, 집 네트워크 주소, 내 이름이 보이는 폴더 경로. 키 값은 가려서 보여 줘요." `
    "Found: a key in the code, a home network address, a folder path with a name. Key values stay masked."

Title "Fix what it found, like the AI would" "찾은 것 고치기" "Your AI suggests each fix and asks before changing anything."
Set-Content -Encoding ascii -Path "unveil-practice\src\config.py" -Value @(
    "import os", "", "API_KEY = os.environ.get(`"OPENAI_API_KEY`", `"`")")
Set-Content -Encoding ascii -Path "unveil-practice\notes.md" -Value @("# My notes", "", "- Receipts go in receipts/")
Write-Host "   src/config.py now reads the key from the computer's settings"
Write-Host "   notes.md: the home server address and the folder path are gone"
$report = Kit @(".unveil\checks\scan.py", "unveil-practice", "--no-gitleaks", "--lang", $Lang)
Check ($code -eq 0) "the check is clear now (exit 0)"
Say ".env 파일과 예전 버전에만 있던 키는 깨끗한 사본에 저절로 빠져요." `
    ".env and the key in an old version stay behind on their own."

# ---------------------------------------------------------------- license
Title "Pick a license (guides/license.md)" "라이선스 고르기" "Says what others may do with your project. Here: MIT."
$null = Kit @(".unveil\checks\license.py", "look", "unveil-practice", "--lang", $Lang)
$null = Kit @(".unveil\checks\license.py", "write", "unveil-practice", "--pick", "mit", "--name", "Mina Park", "--lang", $Lang)
Check ($code -eq 0 -and (Test-Path "unveil-practice\LICENSE")) "LICENSE written"
# The fixes and the license are saved with git first, the way the dry run below
# asks. Otherwise the copy would leave the new LICENSE behind.
$null = Run "git" @("-C", "unveil-practice", "add", "LICENSE", "src/config.py", "notes.md")
$null = Run "git" @("-C", "unveil-practice", "-c", "user.name=Mina Park", "-c", "user.email=mina@example.com",
                    "commit", "-q", "-m", "Move the key out of the code, clean the notes, add a license")
Check ($code -eq 0) "fixes and license saved with git"
Say "고친 것과 라이선스를 git에 저장했어요. 그래야 사본에 같이 들어가요." `
    "The fixes and the license are saved with git, so the copy includes them."

# ---------------------------------------------------------------- clean copy
Title "Look before copying (publish.py --dry-run)" "사본에 들어갈 파일 미리 보기" "Nothing is written yet. You read the list first."
$dry = Kit @(".unveil\checks\publish.py", "unveil-practice", "receipt-buddy", "--dry-run",
            "--author-name", "Mina Park", "--author-email", "mina@example.com", "--lang", $Lang)
Check ($code -eq 0) "dry run ok"
Check (-not (Test-Path "receipt-buddy")) "dry run wrote nothing"

Title "Make the clean copy (publish.py)" "깨끗한 사본 만들기" "A new folder with one fresh version and no old history. Your project stays as it is."
$null = Kit @(".unveil\checks\publish.py", "unveil-practice", "receipt-buddy",
             "--author-name", "Mina Park", "--author-email", "mina@example.com", "--lang", $Lang)
Check ($code -eq 0) "clean copy made"
Check (-not (Test-Path "receipt-buddy\.env")) ".env stayed behind"
Check (-not (Test-Path "receipt-buddy\aws.txt")) "the old backup key file isn't in the copy"
Check (Test-Path "receipt-buddy\LICENSE") "the license is in the copy"
$commits = (git -C receipt-buddy rev-list --count --all)
Check ($commits -eq "1") "the copy has one fresh commit, no old history"
$history = (git -C receipt-buddy log -p --all) -join "`n"
Check ($history -notmatch "PRACTICEonly") "no key anywhere in the copy's history"

Title "Run the copied app" "사본에서 앱이 잘 도는지 보기" "The copy still works."
Push-Location receipt-buddy
$null = Run $python (@($py) + @("src\app.py"))
Pop-Location
Check ($code -eq 0) "the app in the copy runs"

# ---------------------------------------------------------------- reveal and online
Title "The reveal card (card.py)" "공개 전 카드" "What people will see first."
$card = Kit @(".unveil\checks\card.py", "receipt-buddy", "--lang", $Lang)
Check ($code -eq 0 -and $card -match "Receipt Buddy") "card shows the project"
# Running the app above left a __pycache__ folder in the copy. The card counts
# only what will be shared.
$cardInfo = (& (Get-Command $python -CommandType Application | Select-Object -First 1).Source @($py) `
    ".unveil\checks\card.py" "receipt-buddy" "--json") -join "`n" | ConvertFrom-Json
$shared = @(git -C receipt-buddy ls-files).Count
Check ($cardInfo.files -eq $shared) "the card counts the $shared shared files, not leftovers from running the app"

Title "Steps for GitHub Desktop (nothing is pushed)" "GitHub Desktop으로 올리는 방법" "Putting it online is your own step. Nothing has left this computer."
$push = Kit @(".unveil\checks\publish.py", "receipt-buddy", "--push", "desktop", "--i-reviewed-the-file-list", "--lang", $Lang)
Check ($code -eq 0) "the copy is ready for GitHub Desktop"

if (-not $Tour) {
Title "Terminal way: the commands it prints (not run)"
$push = Kit @(".unveil\checks\publish.py", "receipt-buddy", "--push", "https://github.com/example/receipt-buddy.git",
             "--i-reviewed-the-file-list", "--lang", $Lang)
Check ($code -eq 0 -and $push -match "git push -u origin main") "push commands printed, nothing sent"
}

# ---------------------------------------------------------------- share
Title "Get a post ready (share.py), text on the clipboard" "알릴 글 준비하기" "Opens the posting page with the title filled in. You press the button yourself."
# Korean text built from code points so this file stays ASCII.
$hello = -join ([char[]](0xC601, 0xC218, 0xC99D, 0x0020, 0xC815, 0xB9AC, 0xD558, 0xB294, 0x0020, 0xC791, 0xC740, 0x0020, 0xB3C4, 0xAD6C))
$post = "Receipt Buddy: $hello (receipts to a monthly summary) - " + [char]0x2713
[IO.File]::WriteAllText("$Work\post.txt", $post, (New-Object Text.UTF8Encoding($false)))
$null = Kit @(".unveil\checks\share.py", "--site", "hn", "--title", "Show HN: Receipt Buddy",
             "--url", "https://github.com/example/receipt-buddy", "--text-file", "$Work\post.txt", "--copy", "--lang", $Lang)
Check ($code -eq 0) "share page link made (the browser isn't opened here)"
$clip = [string](Get-Clipboard -Raw)
$clip = $clip.TrimEnd([char[]]"`r`n")
if (-not $Tour) { Write-Host ("   clipboard now holds: " + $clip) }
Check ($clip.Length -eq 0 -or [int]$clip[0] -ne 0xFEFF) "no hidden mark at the start of the pasted text"
Check ([string]::Equals($clip, $post, [StringComparison]::Ordinal)) "the post text, Korean included, is on the Windows clipboard exactly"
Say "글은 클립보드에 들어가 있어요. 붙여 넣고, 올리기 버튼은 내가 직접 눌러요." `
    "The text is on the clipboard. Paste it, and press Post yourself."

# ---------------------------------------------------------------- show
if (-not $Tour) {
Title "Video script and its check (show.py)"
$null = Kit @(".unveil\checks\show.py", "tape", "receipt-buddy", "--lang", $Lang)
Check ($code -eq 0 -and (Test-Path "receipt-buddy-show\demo.tape")) "video script written next to the copy"
$null = Kit @(".unveil\checks\show.py", "check", "receipt-buddy-show\demo.tape", "--lang", $Lang)
Check ($code -eq 0) "nothing private in the video script"
}

# ---------------------------------------------------------------- done
Write-Host ""
if ($failures.Count -eq 0) {
    if ($Tour) {
        Write-Host "  끝. 처음부터 여기까지, 아무것도 이 컴퓨터 밖으로 나가지 않았어요." -ForegroundColor Green
        Write-Host "  Done. From start to here, nothing left this computer." -ForegroundColor Green
    } else {
        Write-Host "All steps passed on Windows." -ForegroundColor Green
    }
    $result = 0
} else {
    Write-Host ("{0} step(s) failed:" -f $failures.Count) -ForegroundColor Red
    $failures | ForEach-Object { Write-Host ("  - " + $_) -ForegroundColor Red }
    $result = 1
}
Start-Sleep -Seconds ($Pause * 2)
if ($Log) { Stop-Transcript | Out-Null }
exit $result
