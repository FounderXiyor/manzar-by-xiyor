# XIYOR installer for Windows.   usage: powershell -ExecutionPolicy Bypass -File install.ps1 [-Qwen] [-NoSetup] [-Only xiyor,xiyor-captions]
# Copies every skill in skills/ to ~/.claude/skills/<name> (Claude) and ~/.agents/skills/<name> (Codex, ChatGPT, Gemini, Cursor, ...),
# adds /xiyor commands where supported, then runs setup. Mirrors each skill (removes files a new version dropped) but never touches learnings/ (your taste and history) or installed node_modules.
# The specialist skills run on the core skill "xiyor", so it is always installed.
param([switch]$Qwen, [switch]$NoSetup, [string[]]$Only)
$ErrorActionPreference = 'Stop'
$src = Split-Path -Parent $MyInvocation.MyCommand.Path
$skills = Get-ChildItem (Join-Path $src 'skills') -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'SKILL.md') }
if ($Only) { $skills = $skills | Where-Object { $Only -contains $_.Name -or $_.Name -eq 'xiyor' } }
$roots = @((Join-Path $HOME '.claude\skills'), (Join-Path $HOME '.agents\skills'))
foreach ($r in $roots) {
  foreach ($s in $skills) {
    $t = Join-Path $r $s.Name
    New-Item -ItemType Directory -Force $t | Out-Null
    $keep = Test-Path (Join-Path $t 'learnings')
    $xd = @('.git', 'node_modules', '__pycache__'); if ($keep) { $xd += 'learnings' }
    robocopy $s.FullName $t /MIR /NFL /NDL /NJH /NJS /NP /XD $xd | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "copy failed: $($s.Name) -> $t" }
    Write-Host "skill -> $t"
  }
}
$cmds = @(
  @{ dir = (Join-Path $HOME '.gemini\commands'); file = 'xiyor.toml'; from = 'integrations\gemini\xiyor.toml' },
  @{ dir = (Join-Path $HOME '.codex\prompts');   file = 'xiyor.md';   from = 'integrations\codex\xiyor.md' },
  @{ dir = (Join-Path $HOME '.cursor\commands'); file = 'xiyor.md';   from = 'integrations\cursor\xiyor.md' })
foreach ($c in $cmds) {
  if (Test-Path (Split-Path $c.dir)) { New-Item -ItemType Directory -Force $c.dir | Out-Null; Copy-Item (Join-Path $src $c.from) (Join-Path $c.dir $c.file) -Force; Write-Host "command -> $(Join-Path $c.dir $c.file)" }
}
if (-not $NoSetup) {
  $setup = Join-Path $roots[0] 'xiyor\scripts\setup.ps1'
  if ($Qwen) { & $setup -Qwen } else { & $setup }
}
Write-Host "`nDone. In Claude Code type /xiyor ...   In Codex: `$xiyor ...   In Gemini CLI: /xiyor ..."
