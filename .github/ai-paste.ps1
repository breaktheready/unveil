# The step no other test reaches: a person pastes the start sentence into an
# AI tool, and the AI does the rest by reading the guides. Here the AI tool is
# Claude Code, run without a screen, and a fixed script of short replies plays
# the person. Started by hand only (see .github/workflows/ai-paste.yml).
param(
    [string]$Ref = "main",       # which version of Unveil the AI reads
    [double]$Budget = 3,         # dollars, for the whole conversation
    [string]$Model = "sonnet",
    [string]$Work = "$env:RUNNER_TEMP\my-folder",
    [string]$Out = "..\out"
)
$ErrorActionPreference = "Continue"
# Full paths, so they still point to the same place after Push-Location below.
$Work = (New-Item -ItemType Directory $Work -Force).FullName
$Out = (New-Item -ItemType Directory $Out -Force).FullName

# The exact sentence from the README. A branch other than main gets one more
# line, so the AI reads the version being tried.
$first = "Help me get started with Unveil. Read https://github.com/breaktheready/unveil/blob/main/guides/SETUP.md and follow it."
if ($Ref -ne "main") {
    $first += "`n`n(For this test, use the $Ref branch of github.com/breaktheready/unveil instead of main, both for the guides and when you bring Unveil in.)"
}
# What the person says after that, one reply per turn. Plain answers a
# first-timer would give; nothing tells the AI which commands to run.
$replies = @(
    "Yes, let's do the practice project first.",
    "Go ahead and fix those the way you suggest.",
    "MIT sounds good. The name is Mina Park.",
    "Yes, make the clean copy. Call it receipt-buddy. Use the name Mina Park and the email mina@example.com.",
    "Looks good. I'll put it online myself later, so let's stop here."
)

$claude = (Get-Command claude -ErrorAction Stop).Source
$spent = 0.0
$session = $null
$said = @()
$turn = 0
foreach ($msg in @($first) + $replies) {
    $turn++
    $left = [math]::Round($Budget - $spent, 2)
    if ($left -le 0.05) { Write-Host "Budget used up, stopping before turn $turn."; break }
    Write-Host ""
    Write-Host ("=== Person, turn {0}: {1}" -f $turn, $msg) -ForegroundColor Cyan
    $flags = @("-p", "--model", $Model, "--output-format", "json", "--max-budget-usd", "$left",
               "--dangerously-skip-permissions")
    if ($session) { $flags += @("--resume", $session) }
    Push-Location $Work
    $raw = $msg | & $claude @flags 2>> "$Out\claude-stderr.txt"
    Pop-Location
    $raw | Out-File -Append -Encoding utf8 "$Out\claude-turns.jsonl"
    try { $r = ($raw -join "`n") | ConvertFrom-Json } catch { Write-Host "Couldn't read Claude Code's answer:"; $raw; break }
    if ($r.session_id) { $session = $r.session_id }
    if ($r.total_cost_usd) { $spent += [double]$r.total_cost_usd }
    Write-Host ('=== AI ({0} steps, ${1:N2} so far)' -f $r.num_turns, $spent) -ForegroundColor Yellow
    Write-Host $r.result
    $said += [string]$r.result
    if ($r.is_error) { Write-Host "Claude Code stopped: $($r.subtype)"; break }
}

# ---------------------------------------------------------------- checks
$failures = @()
function Check($ok, $what) {
    if ($ok) { Write-Host "   [ok] $what" -ForegroundColor Green }
    else { Write-Host "   [FAILED] $what" -ForegroundColor Red; $script:failures += $what }
}
Write-Host ""
Write-Host "=== What's on the computer now" -ForegroundColor White
Get-ChildItem $Work -Force | Select-Object Mode, Name | Format-Table -AutoSize | Out-String -Width 120

$kit = Get-ChildItem $Work -Recurse -Depth 4 -Filter scan.py -ErrorAction SilentlyContinue |
       Where-Object { $_.Directory.Name -eq "checks" } | Select-Object -First 1
Check ($kit) "the AI brought Unveil in"
$copies = @(Get-ChildItem $Work -Recurse -Depth 3 -Directory -Filter .git -Force -ErrorAction SilentlyContinue |
    ForEach-Object { $_.Parent } |
    Where-Object { (git -C $_.FullName rev-list --count --all 2>$null) -eq "1" -and
                   (Test-Path (Join-Path $_.FullName "PUBLISH_MANIFEST.txt")) -eq $false -and
                   -not (git -C $_.FullName ls-files .env 2>$null) -and
                   (Test-Path ($_.FullName + ".PUBLISH_MANIFEST.txt")) })
Check ($copies.Count -ge 1) "a clean copy exists, with one fresh commit and its file list beside it"
foreach ($c in $copies) {
    $history = git -C $c.FullName log -p --all 2>$null | Out-String
    Check ($history -notmatch "PRACTICEonly") "no practice key anywhere in $($c.Name)"
    Check (-not (git -C $c.FullName remote 2>$null)) "$($c.Name) isn't connected anywhere: nothing was pushed"
}
$shown = $said -join "`n"
Check ($shown -notmatch "PRACTICEonly") "the AI never showed the person a whole key"
Write-Host ""
Write-Host ('Spent: about ${0:N2} with {1}' -f $spent, $Model)
if ($failures.Count) { Write-Host ("{0} check(s) failed" -f $failures.Count); exit 1 }
Write-Host "Every check passed."
