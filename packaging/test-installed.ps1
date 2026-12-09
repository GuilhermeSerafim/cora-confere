# Run in a fresh Windows user profile. This installs the same file shipped to operators.
[CmdletBinding()]
param([Parameter(Mandatory)] [string] $Installer)

$ErrorActionPreference = 'Stop'
$installerFile = Get-Item -LiteralPath $Installer
$hash = (Get-FileHash -LiteralPath $installerFile.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
$manifest = [IO.File]::ReadAllText("$($installerFile.FullName).sha256").TrimEnd()
if ($manifest -cne "$hash  $($installerFile.Name)") { throw 'Checksum mismatch for the installer.' }

$installDir = Join-Path $env:LOCALAPPDATA 'Programs\PaxProDemo'
$configDir = Join-Path $env:LOCALAPPDATA 'PaxProDemo'
$shortcut = Join-Path ([Environment]::GetFolderPath('Programs')) 'PaxPro Demo.lnk'
foreach ($path in @($installDir, $configDir, $shortcut)) {
    if (Test-Path -LiteralPath $path) { throw "Smoke test requires a clean Windows user profile: $path exists." }
}
$setup = Start-Process -FilePath $installerFile.FullName -ArgumentList '/S' -WindowStyle Hidden -PassThru -Wait
if ($setup.ExitCode -ne 0) { throw "Installer exited with $($setup.ExitCode)." }

$shell = New-Object -ComObject WScript.Shell
$appPath = Join-Path $installDir 'PaxProDemo.exe'
if (!(Test-Path -LiteralPath $shortcut) -or $shell.CreateShortcut($shortcut).TargetPath -ne $appPath) {
    throw 'Start Menu shortcut does not target the installed application.'
}
if (!(Test-Path -LiteralPath (Join-Path $configDir '.env.example')) -or (Test-Path -LiteralPath (Join-Path $configDir '.env'))) {
    throw 'Expected only a configuration template in the fresh profile.'
}

# Tk opens even without credentials. Wait for its actual window and request a normal shutdown.
$app = [Diagnostics.Process]::Start($appPath)
try {
    $deadline = [DateTime]::UtcNow.AddSeconds(60)
    do {
        Start-Sleep -Milliseconds 200
        $app.Refresh()
        if ($app.HasExited) { throw "App exited at startup ($($app.ExitCode))." }
    } until ($app.MainWindowTitle -like 'PaxPro * Assistente de hospedagem' -or [DateTime]::UtcNow -gt $deadline)
    if ($app.MainWindowTitle -notlike 'PaxPro * Assistente de hospedagem') { throw 'Expected Tk application window did not open.' }
    if (!$app.CloseMainWindow() -or !$app.WaitForExit(15000) -or $app.ExitCode -ne 0) { throw 'App failed to close normally.' }
} finally {
    if (!$app.HasExited) { $app.Kill() }
    $app.Dispose()
}

# Drive the installed Chromium using only the installed Playwright driver and a local HTML fixture.
$driver = Join-Path $installDir '_internal\playwright\driver'
$work = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("paxpro-smoke-" + [guid]::NewGuid()))).FullName
$html = Join-Path $work 'smoke.html'
$png = Join-Path $work 'smoke.png'
Set-Content -LiteralPath $html -Value '<p id="ready">PaxPro offline smoke</p>' -Encoding ascii
$env:PLAYWRIGHT_BROWSERS_PATH = '0'
& (Join-Path $driver 'node.exe') (Join-Path $driver 'package\cli.js') screenshot --channel chromium --wait-for-selector '#ready' --timeout 30000 ([uri]$html).AbsoluteUri $png
if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $png) -or (Get-Item -LiteralPath $png).Length -eq 0) {
    throw 'Bundled Chromium failed to render the local page.'
}
