# video-studio-skill installer for Windows (PowerShell).
# Usage (from a cloned copy):  powershell -ExecutionPolicy Bypass -File install\install.ps1 [-Target claude|agents|gemini|all]
# Installs NO system packages; only clones/updates this repository and runs the health check.
param([string]$Target = "auto")
$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/Mateus-Nogueira-GT/video-studio-skill.git"
$Name = "video-studio-skill"
$Src = Split-Path -Parent $PSScriptRoot
function DestFor($t) {
  switch ($t) {
    "claude" { return Join-Path $env:USERPROFILE ".claude\skills\$Name" }
    "agents" { return Join-Path $env:USERPROFILE ".agents\skills\$Name" }
    "gemini" { return Join-Path $env:USERPROFILE ".gemini\skills\$Name" }
  }
}
$targets = @()
if ($Target -eq "auto") {
  if (Test-Path "$env:USERPROFILE\.claude") { $targets += "claude" }
  if ((Test-Path "$env:USERPROFILE\.codex") -or (Test-Path "$env:USERPROFILE\.agents") -or (Test-Path "$env:USERPROFILE\.cursor")) { $targets += "agents" }
  if (Test-Path "$env:USERPROFILE\.gemini") { $targets += "gemini" }
  if ($targets.Count -eq 0) { $targets = @("claude", "agents") }
} elseif ($Target -eq "all") { $targets = @("claude", "agents", "gemini") } else { $targets = @($Target) }

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Host "Git is not installed. Install it with:  winget install --id Git.Git -e   then run this again."; exit 1
}
foreach ($t in $targets) {
  $d = DestFor $t
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $d) | Out-Null
  if ((Resolve-Path $Src).Path -eq $d) { Write-Host "* ${t}: already installed here ($d)" }
  elseif (Test-Path "$d\.git") { Write-Host "* ${t}: updating $d"; git -C $d pull --ff-only }
  elseif (Test-Path $d) { Write-Host "* ${t}: $d exists and is not a git clone - leaving it untouched" }
  else { git clone --quiet $RepoUrl $d; Write-Host "* ${t}: installed to $d" }
}
$py = (Get-Command py -ErrorAction SilentlyContinue)
if (-not $py) { $py = (Get-Command python -ErrorAction SilentlyContinue) }
$first = DestFor $targets[0]
if (-not $py) {
  Write-Host "`nPython was not found. Install it with:  winget install --id Python.Python.3.12 -e"
  Write-Host "Then run:  py `"$first\scripts\vstudio.py`" doctor"; exit 0
}
Write-Host ""
& $py.Source "$first\scripts\vstudio.py" doctor
Write-Host "`nDone. Restart your agent and ask, for example:"
Write-Host '  "Adicione legendas dinamicas no video C:\Users\voce\Desktop\meu-video.mp4"'
