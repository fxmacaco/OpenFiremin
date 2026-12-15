# Builds Firemin from src/ into a ready-to-use build/ folder.
# Usage: .\build.ps1 [-AutoIt <AutoIt 3.3.16.1 folder>]
param([string]$AutoIt = "${env:ProgramFiles(x86)}\AutoIt3")
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$src = Join-Path $root 'src'
$out = Join-Path $root 'build'

if (-not (Test-Path "$AutoIt\Aut2Exe\Aut2exe_x64.exe")) {
    $port = Join-Path $env:LOCALAPPDATA 'Programs\REA-Tools\autoit-3.3.16.1\install'
    if (Test-Path "$port\Aut2Exe\Aut2exe_x64.exe") { $AutoIt = $port }
    else { throw "Aut2Exe not found. Install AutoIt 3.3.16.1 or pass -AutoIt <folder>." }
}

if (Test-Path $out) { Remove-Item $out -Recurse -Force }
New-Item -ItemType Directory $out | Out-Null
$exe = Join-Path $out 'Firemin.exe'

# version and main icon: same values as the #AutoIt3Wrapper_Res_* directives in the source
$a2e = @(
    '/in', "`"$src\Firemin.au3`"", '/out', "`"$exe`"", '/x64', '/nopack', '/comp', '4',
    '/icon', "`"$src\Resources\Icons\Firemin.ico`"",
    '/fileversion', '11.8.3.8520', '/productversion', '11.0.0.0',
    '/companyname', 'Rizonesoft', '/productname', 'Firemin',
    '/filedescription', 'Firemin', '/comments', 'Firemin',
    '/legalcopyright', "`"$([char]0xA9) 2023 Rizonesoft`"",
    '/execlevel', 'asinvoker'
)
$p = Start-Process "$AutoIt\Aut2Exe\Aut2exe_x64.exe" -ArgumentList $a2e -PassThru -NoNewWindow
if (-not $p.WaitForExit(300000) -or -not (Test-Path $exe)) { throw 'Aut2Exe falhou' }

# icons 201-272 (#AutoIt3Wrapper_Res_Icon_Add)
& "$root\tools\embed-icons.ps1" "$src\Firemin.au3" $exe

# folders the program expects next to the exe
foreach ($d in 'Language', 'Processing', 'Docs') { Copy-Item "$src\data\$d" "$out\$d" -Recurse }

"done: $exe"
"version: $((Get-Item $exe).VersionInfo.FileVersion)"
