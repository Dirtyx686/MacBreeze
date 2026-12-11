$ErrorActionPreference = 'Stop'
function Get-Sha256([string]$path) {
    $stream = [IO.File]::OpenRead($path)
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($algorithm.ComputeHash($stream)).Replace('-', '') }
    finally { $algorithm.Dispose(); $stream.Dispose() }
}
$projectRoot = Split-Path $PSScriptRoot -Parent
$installer = Join-Path $projectRoot 'dist\PawnIO_setup.exe'
$expected = '1F519A22E47187F70A1379A48CA604981C4FCF694F4E65B734AAA74A9FBA3032'
$module = Join-Path $projectRoot 'dist\AppleT2Smc.bin'
if ((Get-Sha256 $module) -ne '127DC1D3E58B41D2397772669736E9F366A0908FC2EA16745DDF74E685766821') {
    throw 'AppleT2Smc.bin differs from the signed module in PawnIO.Modules 0.2.12.'
}
if ((Test-Path -LiteralPath $installer) -and (Get-Sha256 $installer) -eq $expected) {
    Write-Output 'Official PawnIO 2.2.0 installer and signed SMC module verified.'
    exit 0
}
$part = $installer + '.' + [Guid]::NewGuid().ToString('N') + '.part'
try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $client = New-Object Net.WebClient
    try { $client.DownloadFile('https://github.com/namazso/PawnIO.Setup/releases/download/2.2.0/PawnIO_setup.exe', $part) }
    finally { $client.Dispose() }
    if ((Get-Sha256 $part) -ne $expected) { throw 'PawnIO installer checksum mismatch.' }
    Move-Item -LiteralPath $part -Destination $installer -Force
} finally {
    if (Test-Path -LiteralPath $part) { Remove-Item -LiteralPath $part }
}
Write-Output 'PawnIO downloaded and verified. No software or drivers were installed.'
