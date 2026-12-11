# MacBreeze 2.2 - compatibility launcher for the separate in-app T2 setup.
# Opens MacBreeze only. No driver removals or Windows boot-setting changes.
$ErrorActionPreference = 'Stop'
$mbApp = Join-Path $PSScriptRoot 'MacBreeze.exe'
if (-not (Test-Path -LiteralPath $mbApp)) {
    $mbApp = Join-Path (Split-Path $PSScriptRoot -Parent) 'build\MacBreeze.exe'
}
if (-not (Test-Path -LiteralPath $mbApp)) { throw 'MacBreeze.exe not found. Run build.bat or extract the full Windows package.' }
Write-Output 'Open MacBreeze. If the T2 connection needs PawnIO, use the separate setup button and review its confirmation.'
Start-Process -FilePath $mbApp -Verb RunAs
