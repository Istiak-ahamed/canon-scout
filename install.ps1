<#
.SYNOPSIS
  Cross-agent installer for canon-scout (Windows PowerShell 5.1+ / PowerShell 7+).

.DESCRIPTION
  Installs the canonical skill from skills/canon-scout into Claude Code,
  OpenAI Codex CLI, and/or Antigravity (AGY) using directory junctions/symlinks
  (default, for instant `git pull` updates) or copy mode.

.EXAMPLE
  .\install.ps1 -All -Local -WithAgent
  .\install.ps1 -Claude -Global -WithAgent
  .\install.ps1 -Codex -Agy -Local -Copy
#>
[CmdletBinding()]
param(
  [switch]$Claude,
  [switch]$Codex,
  [switch]$Agy,
  [switch]$All,
  [switch]$Local,
  [switch]$Global,
  [string]$Target = (Get-Location).Path,
  [switch]$Symlink,
  [switch]$Copy,
  [switch]$WithAgent,
  [switch]$Force,
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"

if ($All) {
  $Claude = $true
  $Codex = $true
  $Agy = $true
}

if (-not ($Claude -or $Codex -or $Agy)) {
  Write-Host "Select at least one target: -Claude, -Codex, -Agy, or -All." -ForegroundColor Yellow
  Write-Host "Examples:"
  Write-Host "  .\install.ps1 -All -Local -WithAgent"
  Write-Host "  .\install.ps1 -Claude -Global -WithAgent"
  Write-Host "  .\install.ps1 -Codex -Agy -Local -Copy"
  exit 1
}

if ($Local -and $Global) {
  throw "Cannot specify both -Local and -Global."
}

$Scope = if ($Global) { "global" } else { "local" }
$Mode = if ($Copy) { "copy" } else { "symlink" }

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SourceSkillDir = Join-Path $RepoRoot "skills\canon-scout"
$SourceAgentFile = Join-Path $RepoRoot "agents\canon-scout.md"

if (-not (Test-Path (Join-Path $SourceSkillDir "SKILL.md"))) {
  throw "Canonical skill not found at $SourceSkillDir\SKILL.md"
}

function Confirm-Overwrite {
  param([string]$Destination)
  if (-not (Test-Path -LiteralPath $Destination)) {
    return $true
  }
  if ($Force) {
    return $true
  }
  $answer = Read-Host "Target already exists: $Destination. Overwrite? [y/N]"
  if ($answer -match '^(y|yes)$') {
    return $true
  }
  Write-Host "Skipped: $Destination" -ForegroundColor Yellow
  return $false
}

function Remove-ExistingTarget {
  param([string]$Destination)
  if (-not (Test-Path -LiteralPath $Destination)) {
    return
  }
  $item = Get-Item -LiteralPath $Destination -Force
  if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
    if ($item.PSIsContainer) {
      [System.IO.Directory]::Delete($Destination, $false)
    } else {
      [System.IO.File]::Delete($Destination)
    }
  } else {
    Remove-Item -LiteralPath $Destination -Recurse -Force
  }
}

function Install-ItemSafe {
  param(
    [string]$Source,
    [string]$Destination,
    [string]$Label,
    [bool]$IsDir
  )

  if ((Resolve-Path $Source).Path -eq $Destination) {
    Write-Host "Skipped (source and destination are identical): $Destination" -ForegroundColor Yellow
    return
  }

  if ($DryRun) {
    Write-Host "[dry-run] ${Label}: $Mode $Source -> $Destination"
    return
  }

  if (-not (Confirm-Overwrite -Destination $Destination)) {
    return
  }

  $parent = Split-Path -Parent $Destination
  if (-not (Test-Path -LiteralPath $parent)) {
    New-Item -ItemType Directory -Path $parent -Force | Out-Null
  }

  Remove-ExistingTarget -Destination $Destination

  if ($Mode -eq "symlink") {
    try {
      if ($IsDir) {
        # Directory junctions work on Windows without Administrator privileges
        New-Item -ItemType Junction -Path $Destination -Target $Source -Force | Out-Null
        Write-Host "[ok] $Label linked (junction) -> $Destination" -ForegroundColor Green
      } else {
        New-Item -ItemType SymbolicLink -Path $Destination -Target $Source -Force | Out-Null
        Write-Host "[ok] $Label symlinked -> $Destination" -ForegroundColor Green
      }
      return
    } catch {
      Write-Host "[warn] Symlink unavailable without Developer Mode/Admin for $Label; falling back to copy." -ForegroundColor Yellow
    }
  }

  if ($IsDir) {
    Copy-Item -LiteralPath $Source -Destination $Destination -Recurse -Force
    $localOverlay = Join-Path $Destination "references\sources.local.md"
    if (Test-Path -LiteralPath $localOverlay) {
      Remove-Item -LiteralPath $localOverlay -Force
    }
  } else {
    Copy-Item -LiteralPath $Source -Destination $Destination -Force
  }
  Write-Host "[ok] $Label copied -> $Destination" -ForegroundColor Green
}

$HomeDir = $env:USERPROFILE
if (-not $HomeDir) { $HomeDir = $HOME }

if ($Scope -eq "global") {
  $ClaudeSkillDest = Join-Path $HomeDir ".claude\skills\canon-scout"
  $ClaudeAgentDest = Join-Path $HomeDir ".claude\agents\canon-scout.md"
  $CodexSkillDest  = Join-Path $HomeDir ".codex\skills\canon-scout"
  $AgySkillDest    = Join-Path $HomeDir ".gemini\config\skills\canon-scout"
} else {
  $ClaudeSkillDest = Join-Path $Target ".claude\skills\canon-scout"
  $ClaudeAgentDest = Join-Path $Target ".claude\agents\canon-scout.md"
  $CodexSkillDest  = Join-Path $Target ".agents\skills\canon-scout"
  $AgySkillDest    = Join-Path $Target ".agent\skills\canon-scout"
}

Write-Host "Installing canon-scout (scope=$Scope, mode=$Mode)..."

if ($Claude) {
  Install-ItemSafe -Source $SourceSkillDir -Destination $ClaudeSkillDest -Label "Claude Code skill" -IsDir $true
  if ($WithAgent) {
    Install-ItemSafe -Source $SourceAgentFile -Destination $ClaudeAgentDest -Label "Claude Code sub-agent" -IsDir $false
  }
}

if ($Codex) {
  Install-ItemSafe -Source $SourceSkillDir -Destination $CodexSkillDest -Label "Codex CLI skill" -IsDir $true
}

if ($Agy) {
  Install-ItemSafe -Source $SourceSkillDir -Destination $AgySkillDest -Label "Antigravity skill" -IsDir $true
}

Write-Host "Done."
