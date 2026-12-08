# -*- coding: utf-8 -*-
Unicode True
RequestExecutionLevel user
Name "PaxPro Demo"
OutFile "..\dist\PaxProDemo-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\PaxProDemo"
SetCompressor zlib
VIProductVersion 0.1.0.0
VIAddVersionKey ProductName "PaxPro Demo"
VIAddVersionKey FileDescription "Instalador da demonstração de hospedagem"
VIAddVersionKey FileVersion "0.1.0"
VIAddVersionKey LegalCopyright "Projeto Gil"

Page instfiles
Section
    SetShellVarContext current
    SetOutPath "$INSTDIR"
    File "..\dist\PaxProDemo\PaxProDemo.exe"
    SetOutPath "$INSTDIR\_internal"
    File /r /x ".links" /x "chromium_headless_shell-*" "..\dist\PaxProDemo\_internal\*.*"
    SetOutPath "$LOCALAPPDATA\PaxProDemo"
    File ".env.example"
    SetOutPath "$INSTDIR"
    CreateShortcut "$SMPROGRAMS\PaxPro Demo.lnk" "$INSTDIR\PaxProDemo.exe"
SectionEnd
