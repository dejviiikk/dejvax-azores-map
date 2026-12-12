<# Launches ETS2 in an isolated home dir. -Edit starts the built-in Map Editor (-edit europe).
   Writes nothing to the original Documents\Euro Truck Simulator 2. #>
param(
  [string]$EnvRoot = 'C:\dev\dev\dejvax-azores-env',
  [string]$Game = 'D:\SteamLibrary\steamapps\common\Euro Truck Simulator 2\bin\win_x64\eurotrucks2.exe',
  [switch]$Edit,
  [string]$Map = 'europe'
)
$h = Join-Path $EnvRoot 'home'
if (-not (Test-Path $h)) { & (Join-Path $PSScriptRoot 'setup_env.ps1') -EnvRoot $EnvRoot }
$a = @('-homedir', "`"$h`"", '-noworkshop', '-unlimitedlog', '-nointro')
if ($Edit) { $a += @('-edit', $Map) }
$p = Start-Process -FilePath $Game -ArgumentList $a -WorkingDirectory (Split-Path $Game) -PassThru
"PID $($p.Id)  args: $($a -join ' ')"
