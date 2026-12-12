# The whole Unveil journey on a real Windows computer, the way a person's AI
# tool would walk it: check the computer, bring Unveil in, practice project,
# check, fix, license, clean copy, card, GitHub Desktop steps, share page,
# video script. Everything stays on this computer; the keys are the practice
# project's fake ones. Used by .github/workflows/windows-journey.yml.
#
# Kept to plain ASCII so Windows PowerShell 5.1 reads it the same everywhere.
param(
    [string]$Kit,               # a folder holding the Unveil repository
    [string]$Branch = "main",
    [string]$Lang = "en",
    [string]$Work = "$env:TEMP\unveil-journey",
    [int]$Pause = 2,            # seconds between steps, so a video can be followed
    [string]$Log = ""           # also save everything shown to this file
)

# Not "Stop": Windows PowerShell 5.1 would treat git's normal progress lines on
# stderr as errors. Each step checks its own result instead.
$ErrorActionPreference = "Continue"
if ($Log) { Start-Transcript -Path $Log -Force | Out-Null }
$failures = @()
$n = 0

function Title($text) {
    $script:n++
    Write-Host ""
    Write-Host ("== {0}. {1}" -f $script:n, $text) -ForegroundColor Cyan
    Start-Sleep -Seconds $Pause
}

function Check($ok, $what) {
    if ($ok) { Write-Host ("   [ok] " + $what) -ForegroundColor Green }
    else { Write-Host ("   [FAILED] " + $what) -ForegroundColor Red; $script:failures += $what }
}

# Runs a command, shows its output, returns the output text and keeps the exit code.
function Run([string]$exe, [string[]]$argv) {
    Write-Host ("PS> " + $exe + " " + ($argv -join " ")) -ForegroundColor Yellow
    $out = & $exe @argv 2>&1 | ForEach-Object { "$_" }
    $script:code = $LASTEXITCODE
    $out | ForEach-Object { Write-Host $_ }
    return ($out -join "`n")
}

$ko = ($Lang -eq "ko")
Write-Host ("Unveil on Windows, start to finish ({0})" -f $Lang) -ForegroundColor White
Write-Host ("Windows: " + [Environment]::OSVersion.VersionString)
Write-Host ("PowerShell: " + $PSVersionTable.PSVersion)

# ---------------------------------------------------------------- SETUP
Title "Check the computer (guides/SETUP.md step 2)"
Check ($env:OS -eq "Windows_NT") "PowerShell says this is Windows (`$env:OS = $env:OS)"
$null = Run "git" @("--version")
Check ($code -eq 0) "git is there"
$python = $null
foreach ($candidate in @("py", "python", "python3")) {
    if (Get-Command $candidate -ErrorAction SilentlyContinue) {
        $argv = if ($candidate -eq "py") { @("-3", "--version") } else { @("--version") }
        $v = Run $candidate $argv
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
$py = if ($python -eq "py") { @("-3") } else { @() }
function Py([string[]]$argv) { return Run $python ($py + $argv) }

# ---------------------------------------------------------------- bring Unveil in
Title "Bring Unveil in (SETUP.md step 5)"
if (Test-Path $Work) { Remove-Item -Recurse -Force $Work -ErrorAction Stop }
New-Item -ItemType Directory -Path "$Work\unveil-try" | Out-Null
Set-Location "$Work\unveil-try"
$null = Run "git" @("clone", "-q", "--branch", $Branch, $Kit, ".unveil")
Check (Test-Path ".unveil\checks\scan.py") "Unveil is in .unveil"

# ---------------------------------------------------------------- practice
Title "Make the practice project (fake keys only)"
$null = Py @(".unveil\checks\practice.py", "unveil-practice", "--lang", $Lang)
Check ($code -eq 0) "practice project made"

Title "Check it (guides/review.md)"
$report = Py @(".unveil\checks\scan.py", "unveil-practice", "--no-gitleaks", "--lang", $Lang)
Check ($code -eq 1) "the check found something to look at (exit 1)"
Check ($report -match "openai-key") "found the planted OpenAI key in src/config.py"
Check ($report -match "private-ip") "found the private network address"
Check ($report -match "home-path") "found the folder path with a username"
Check ($report -notmatch "PRACTICEonly") "the key value itself is masked"

Title "Fix what it found, like the AI would"
Set-Content -Encoding ascii -Path "unveil-practice\src\config.py" -Value @(
    "import os", "", "API_KEY = os.environ.get(`"OPENAI_API_KEY`", `"`")")
Set-Content -Encoding ascii -Path "unveil-practice\notes.md" -Value @("# My notes", "", "- Receipts go in receipts/")
Write-Host "   src/config.py now reads the key from the computer's settings"
Write-Host "   notes.md: the home server address and the folder path are gone"
$report = Py @(".unveil\checks\scan.py", "unveil-practice", "--no-gitleaks", "--lang", $Lang)
Check ($code -eq 0) "the check is clear now (exit 0)"

# ---------------------------------------------------------------- license
Title "Pick a license (guides/license.md)"
$null = Py @(".unveil\checks\license.py", "look", "unveil-practice", "--lang", $Lang)
$null = Py @(".unveil\checks\license.py", "write", "unveil-practice", "--pick", "mit", "--name", "Mina Park", "--lang", $Lang)
Check ($code -eq 0 -and (Test-Path "unveil-practice\LICENSE")) "LICENSE written"

# ---------------------------------------------------------------- clean copy
Title "Look before copying (publish.py --dry-run)"
$dry = Py @(".unveil\checks\publish.py", "unveil-practice", "receipt-buddy", "--dry-run",
            "--author-name", "Mina Park", "--author-email", "mina@users.noreply.github.com", "--lang", $Lang)
Check ($code -eq 0) "dry run ok"
Check (-not (Test-Path "receipt-buddy")) "dry run wrote nothing"

Title "Make the clean copy (publish.py)"
$null = Py @(".unveil\checks\publish.py", "unveil-practice", "receipt-buddy",
             "--author-name", "Mina Park", "--author-email", "mina@users.noreply.github.com", "--lang", $Lang)
Check ($code -eq 0) "clean copy made"
Check (-not (Test-Path "receipt-buddy\.env")) ".env stayed behind"
Check (-not (Test-Path "receipt-buddy\aws.txt")) "the old backup key file isn't in the copy"
$commits = (git -C receipt-buddy rev-list --count --all)
Check ($commits -eq "1") "the copy has one fresh commit, no old history"
$history = (git -C receipt-buddy log -p --all) -join "`n"
Check ($history -notmatch "PRACTICEonly") "no key anywhere in the copy's history"

Title "Run the copied app"
Push-Location receipt-buddy
$null = Run $python ($py + @("src\app.py"))
Pop-Location
Check ($code -eq 0) "the app in the copy runs"

# ---------------------------------------------------------------- reveal and online
Title "The reveal card (card.py)"
$card = Py @(".unveil\checks\card.py", "receipt-buddy", "--lang", $Lang)
Check ($code -eq 0 -and $card -match "Receipt Buddy") "card shows the project"

Title "Steps for GitHub Desktop (nothing is pushed)"
$push = Py @(".unveil\checks\publish.py", "receipt-buddy", "--push", "desktop", "--i-reviewed-the-file-list", "--lang", $Lang)
Check ($code -eq 0) "the copy is ready for GitHub Desktop"

Title "Terminal way: the commands it prints (not run)"
$push = Py @(".unveil\checks\publish.py", "receipt-buddy", "--push", "https://github.com/example/receipt-buddy.git",
             "--i-reviewed-the-file-list", "--lang", $Lang)
Check ($code -eq 0 -and $push -match "git push -u origin main") "push commands printed, nothing sent"

# ---------------------------------------------------------------- share
Title "Get a post ready (share.py), text on the clipboard"
# Korean text built from code points so this file stays ASCII.
$hello = -join ([char[]](0xC601, 0xC218, 0xC99D, 0x0020, 0xC815, 0xB9AC, 0xD558, 0xB294, 0x0020, 0xC791, 0xC740, 0x0020, 0xB3C4, 0xAD6C))
$post = "Receipt Buddy: $hello (receipts to a monthly summary) - " + [char]0x2713
[IO.File]::WriteAllText("$Work\post.txt", $post, (New-Object Text.UTF8Encoding($false)))
$null = Py @(".unveil\checks\share.py", "--site", "hn", "--title", "Show HN: Receipt Buddy",
             "--url", "https://github.com/example/receipt-buddy", "--text-file", "$Work\post.txt", "--copy", "--lang", $Lang)
Check ($code -eq 0) "share page link made (the browser isn't opened here)"
$clip = (Get-Clipboard -Raw)
if ($clip) { $clip = $clip.Trim() }
Write-Host ("   clipboard now holds: " + $clip)
Check ($clip -eq $post) "the post text, Korean included, is on the Windows clipboard exactly"

# ---------------------------------------------------------------- show
Title "Video script and its check (show.py)"
$null = Py @(".unveil\checks\show.py", "tape", "receipt-buddy", "--lang", $Lang)
Check ($code -eq 0 -and (Test-Path "receipt-buddy-show\demo.tape")) "video script written next to the copy"
$null = Py @(".unveil\checks\show.py", "check", "receipt-buddy-show\demo.tape", "--lang", $Lang)
Check ($code -eq 0) "nothing private in the video script"

# ---------------------------------------------------------------- done
Write-Host ""
if ($failures.Count -eq 0) {
    Write-Host "All steps passed on Windows." -ForegroundColor Green
    $result = 0
} else {
    Write-Host ("{0} step(s) failed:" -f $failures.Count) -ForegroundColor Red
    $failures | ForEach-Object { Write-Host ("  - " + $_) -ForegroundColor Red }
    $result = 1
}
Start-Sleep -Seconds ($Pause * 2)
if ($Log) { Stop-Transcript | Out-Null }
exit $result
