<#
Creates an ISOLATED ETS2 home directory for development (used with -homedir).
Never touches Documents\Euro Truck Simulator 2 (profile dejvax2, config.cfg, mods): it only READS
the original mod folder and creates hard links (no copy, no write to originals).
Included: the 4 official ProMods maps + their asset/model/media packages + official connector.
Excluded on purpose: Iberia Rework (promods_eu_285_ib_rw*) and every other unofficial mod.
#>
param(
  [string]$EnvRoot = 'C:\dev\dev\dejvax-azores-env',
  [string]$SourceMods = "$env:USERPROFILE\Documents\Euro Truck Simulator 2\mod"
)
$ErrorActionPreference = 'Stop'
$home_ = Join-Path $EnvRoot 'home'
$modDir = Join-Path $home_ 'Euro Truck Simulator 2\mod'   # verified: -homedir X => X\Euro Truck Simulator 2\
New-Item -ItemType Directory -Force $modDir | Out-Null
if ((Get-Item $SourceMods).PSDrive.Name -ne (Get-Item $modDir).PSDrive.Name) { throw 'Hard links need the same drive for env and source mods.' }
$list = Get-Content (Join-Path $PSScriptRoot 'promods_reference.txt') | Where-Object { $_ -and $_ -notmatch '^\s*#' }
foreach ($f in $list) {
  $src = Join-Path $SourceMods $f; $dst = Join-Path $modDir $f
  if (-not (Test-Path $src)) { Write-Warning "MISSING in source: $f"; continue }
  if (-not (Test-Path $dst)) { New-Item -ItemType HardLink -Path $dst -Target $src | Out-Null }
  "{0}  {1:N0} B" -f $f, (Get-Item $dst).Length
}
"Env home: $home_"
