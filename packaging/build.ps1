[CmdletBinding()]
param(
    [string] $Python,
    [string] $MakeNSIS = 'makensis.exe'
)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
if (!$Python) { $Python = Join-Path $project '.venv\Scripts\python.exe' }
$compiler = (Get-Command $MakeNSIS -CommandType Application -ErrorAction Stop).Source
$browserPath = $env:PLAYWRIGHT_BROWSERS_PATH
Push-Location $project
try {
    $env:PLAYWRIGHT_BROWSERS_PATH = '0'
    & $Python -m playwright install chromium
    if ($LASTEXITCODE) { throw 'Falha ao preparar o Chromium.' }

    & $Python -m PyInstaller --noconfirm --windowed --onedir --name PaxProDemo --paths . --specpath build --distpath dist --workpath build paxpro_demo/__main__.py
    if ($LASTEXITCODE) { throw 'Falha ao empacotar o aplicativo.' }

    & $compiler /V2 (Join-Path $PSScriptRoot 'instalador.nsi')
    if ($LASTEXITCODE) { throw 'Falha ao compilar o instalador NSIS.' }
    $installer = Get-Item -LiteralPath 'dist\PaxProDemo-Setup.exe'
    & $Python packaging/check_version.py --file-version $installer.VersionInfo.FileVersion
    if ($LASTEXITCODE) { throw 'Installer version does not match pyproject.toml.' }
    $digest = (Get-FileHash -LiteralPath $installer.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    [IO.File]::WriteAllText("$($installer.FullName).sha256", "$digest  $($installer.Name)`n", [Text.Encoding]::ASCII)
    $installer
}
finally {
    $env:PLAYWRIGHT_BROWSERS_PATH = $browserPath
    Pop-Location
}
