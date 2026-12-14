# One-click installer for GZH Article Pipeline (Windows PowerShell).
#
#   irm https://raw.githubusercontent.com/lukaizj/gzh-article-pipeline/main/install.ps1 | iex
#
# From a cloned checkout you can also run:
#   .\install.ps1 [-Agent <all|codex|claude|antigravity>] [-Target <dir>] [-NoDeps]
param(
    [ValidateSet("all", "codex", "claude", "antigravity")]
    [string]$Agent = "all",
    [string]$Target = "",
    [switch]$NoDeps,
    [switch]$Help
)

$ErrorActionPreference = "Stop"

if ($Help) {
    Write-Host "Usage: .\install.ps1 [-Agent <all|codex|claude|antigravity>] [-Target <dir>] [-NoDeps]"
    Write-Host "Installs the four bundled skills for Codex, Claude Code and/or Antigravity,"
    Write-Host "then installs the Python dependencies from requirements.txt."
    return
}

$RepoUrl = "https://github.com/lukaizj/gzh-article-pipeline.git"
$ZipUrl = "https://github.com/lukaizj/gzh-article-pipeline/archive/refs/heads/main.zip"
$Skills = @("gzh-article-pipeline", "wechat-content-analysis", "aihot", "last30days")
# Files a previous install may have created locally; keep them across
# reinstalls so credentials and account data are never lost.
$Preserve = @(
    "config.json",
    "references\config.json",
    "account_empirical_profile.json",
    "references\account_empirical_profile.json"
)

# --- Locate or download the source tree -------------------------------------
$SourceDir = ""
if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "gzh-article-pipeline\SKILL.md"))) {
    $SourceDir = $PSScriptRoot
}

if (-not $SourceDir) {
    $CacheDir = $env:GZH_PIPELINE_HOME
    if (-not $CacheDir) {
        $CacheDir = Join-Path $env:LOCALAPPDATA "gzh-article-pipeline"
    }
    if (Test-Path (Join-Path $CacheDir ".git")) {
        Write-Host "Updating existing checkout in $CacheDir ..."
        git -C $CacheDir pull --ff-only
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Could not update; using the existing checkout."
        }
    }
    elseif ((Test-Path $CacheDir) -and (Get-ChildItem $CacheDir -Force | Select-Object -First 1)) {
        throw "$CacheDir already exists and is not a git checkout. Move it aside, or set GZH_PIPELINE_HOME to another directory, then retry."
    }
    elseif (Get-Command git -ErrorAction SilentlyContinue) {
        Write-Host "Downloading GZH Article Pipeline to $CacheDir ..."
        New-Item -ItemType Directory -Force -Path (Split-Path $CacheDir) | Out-Null
        git clone --depth 1 $RepoUrl $CacheDir
        if ($LASTEXITCODE -ne 0) { throw "git clone failed." }
    }
    else {
        Write-Host "Downloading GZH Article Pipeline to $CacheDir ..."
        $TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("gzh-pipeline-" + [System.Guid]::NewGuid().ToString("N"))
        New-Item -ItemType Directory -Force -Path $TmpDir | Out-Null
        try {
            $ZipPath = Join-Path $TmpDir "source.zip"
            Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath
            Expand-Archive -Path $ZipPath -DestinationPath $TmpDir -Force
            New-Item -ItemType Directory -Force -Path (Split-Path $CacheDir) | Out-Null
            Move-Item (Join-Path $TmpDir "gzh-article-pipeline-main") $CacheDir
        }
        finally {
            Remove-Item $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
        }
    }
    $SourceDir = $CacheDir
}

foreach ($skill in $Skills) {
    if (-not (Test-Path (Join-Path $SourceDir "$skill\SKILL.md"))) {
        throw "$SourceDir\$skill\SKILL.md not found; the download looks incomplete."
    }
}

# --- Work out install targets ------------------------------------------------
$Targets = @()
if ($Target) {
    $Targets = @($Target)
}
else {
    if ($Agent -eq "all" -or $Agent -eq "codex") {
        $codexHome = $env:CODEX_HOME
        if (-not $codexHome) { $codexHome = Join-Path $env:USERPROFILE ".codex" }
        $Targets += Join-Path $codexHome "skills"
    }
    if ($Agent -eq "all" -or $Agent -eq "claude") {
        $claudeHome = $env:CLAUDE_CONFIG_DIR
        if (-not $claudeHome) { $claudeHome = Join-Path $env:USERPROFILE ".claude" }
        $Targets += Join-Path $claudeHome "skills"
    }
    if ($Agent -eq "all" -or $Agent -eq "antigravity") {
        $Targets += Join-Path $env:USERPROFILE ".gemini\config\skills"
    }
}

function Install-Skill {
    param([string]$TargetRoot, [string]$Skill)

    $src = Join-Path $SourceDir $Skill
    $dest = Join-Path $TargetRoot $Skill
    New-Item -ItemType Directory -Force -Path $TargetRoot | Out-Null

    $backup = ""
    if (Test-Path $dest) {
        $backup = "$dest.bak." + (Get-Date -Format "yyyyMMddHHmmss")
        if (Test-Path $backup) { $backup = "$backup.$PID" }
        Move-Item $dest $backup
        Write-Host "  ! backed up existing $Skill to $backup"
    }

    Copy-Item $src $dest -Recurse
    Write-Host "  + $dest (copied)"

    if ($backup -and (Test-Path $backup -PathType Container)) {
        foreach ($rel in $Preserve) {
            $oldFile = Join-Path $backup $rel
            $newFile = Join-Path $dest $rel
            if ((Test-Path $oldFile) -and (-not (Test-Path $newFile))) {
                New-Item -ItemType Directory -Force -Path (Split-Path $newFile) | Out-Null
                Copy-Item $oldFile $newFile
                Write-Host "    restored $rel from the previous install"
            }
        }
    }
}

Write-Host "Installing skills from $SourceDir ..."
foreach ($targetRoot in $Targets) {
    Write-Host $targetRoot
    foreach ($skill in $Skills) {
        Install-Skill -TargetRoot $targetRoot -Skill $skill
    }
}

# --- Python dependencies ------------------------------------------------------
if (-not $NoDeps) {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if (-not $python) { $python = Get-Command py -ErrorAction SilentlyContinue }
    if ($python) {
        Write-Host "Installing Python dependencies ..."
        & $python.Source -m pip install -r (Join-Path $SourceDir "requirements.txt")
        if ($LASTEXITCODE -ne 0) {
            Write-Warning "pip could not install the dependencies automatically."
            Write-Warning "Install them manually with: python -m pip install -r `"$SourceDir\requirements.txt`""
        }
    }
    else {
        Write-Warning "Python not found; skipping dependency install."
        Write-Warning "Install Python 3.9+, then run: python -m pip install -r `"$SourceDir\requirements.txt`""
    }
}

Write-Host ""
Write-Host "Done. Restart your agent (Codex / Claude Code / Antigravity), then try:"
Write-Host ""
Write-Host "  今天选个题"
Write-Host "  用 gzh-article-pipeline 写这篇：<URL>"
Write-Host ""
Write-Host "Offline QA and topic picking work right away. Pushing drafts to WeChat needs"
Write-Host "your Official Account AppID / AppSecret / IP whitelist first - see the"
Write-Host "installation section of the README."
Write-Host ""
Write-Host "To update later, run this installer again."
