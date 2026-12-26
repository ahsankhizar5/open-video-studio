<#
.SYNOPSIS
    One-command Windows restorer for Open Video Studio (keeps C: clean by placing venvs/caches on D:).
.EXAMPLE
    .\setup-windows.ps1
#>
param(
    [string]$PythonExe = "C:\Users\ahsan\AppData\Local\Programs\Python\Python311\python.exe",
    [string]$StudioDriveRoot = "D:\VideoStudio"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Test-Path $PythonExe)) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if (-not $cmd) { throw "Python 3.10+ not found. Pass -PythonExe <path>." }
    $PythonExe = $cmd.Source
}

$VenvDir = Join-Path $StudioDriveRoot "video-analyzer-venv"
$PipCache = Join-Path $StudioDriveRoot "pip-cache"
$NpmCache = Join-Path $StudioDriveRoot "npm-cache"
$TempDir = Join-Path $StudioDriveRoot "temp"
$RemotionDir = Join-Path $StudioDriveRoot "remotion"

New-Item -ItemType Directory -Force -Path $PipCache, $NpmCache, $TempDir | Out-Null
$env:PIP_CACHE_DIR = $PipCache
$env:npm_config_cache = $NpmCache
$env:TEMP = $TempDir
$env:TMP = $TempDir

Write-Host "=== 1. Creating Python venv at $VenvDir ===" -ForegroundColor Cyan
if (-not (Test-Path "$VenvDir\Scripts\python.exe")) {
    & $PythonExe -m venv --system-site-packages $VenvDir
}

Write-Host "=== 2. Installing video-analyzer-mcp (editable) + edge-tts ===" -ForegroundColor Cyan
& "$VenvDir\Scripts\python.exe" -m pip install --upgrade pip
& "$VenvDir\Scripts\python.exe" -m pip install -e (Join-Path $RepoRoot "video-analyzer\video-analyzer-mcp") edge-tts

Write-Host "=== 3. Creating video-analyzer\.env from template (if missing) ===" -ForegroundColor Cyan
$EnvFile = Join-Path $RepoRoot "video-analyzer\.env"
$EnvExample = Join-Path $RepoRoot "video-analyzer\.env.example"
if (-not (Test-Path $EnvFile) -and (Test-Path $EnvExample)) {
    Copy-Item $EnvExample $EnvFile
    Write-Host "Created $EnvFile — paste your free GEMINI_API_KEY (or GROQ_API_KEY / OPENROUTER_API_KEY) inside." -ForegroundColor Yellow
}

if (Test-Path (Join-Path $RemotionDir "package.json")) {
    Write-Host "=== 4. Restoring Three.js + Remotion dependencies in $RemotionDir ===" -ForegroundColor Cyan
    Push-Location $RemotionDir
    npm install --no-audit --no-fund
    Pop-Location
}

Write-Host "=== Setup complete! Run .\studio\studio.cmd --help to verify. ===" -ForegroundColor Green
