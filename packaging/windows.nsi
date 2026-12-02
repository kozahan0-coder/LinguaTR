Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
Name "LinguaTR ${APP_VERSION}"
VIProductVersion "${FILE_VERSION}"
VIAddVersionKey "ProductName" "LinguaTR"
VIAddVersionKey "FileDescription" "LinguaTR Setup"
VIAddVersionKey "ProductVersion" "${APP_VERSION}"
VIAddVersionKey "FileVersion" "${FILE_VERSION}"
VIAddVersionKey "LegalCopyright" "LinguaTR Project"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\LinguaTR9"
RequestExecutionLevel user
SetCompressor zlib
BrandingText "LinguaTR"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Turkish"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "LinguaTR 64 bit Windows gerektirir."
    Abort
  ${EndIf}
FunctionEnd
Section
  SetOutPath "$INSTDIR"
  File /r "${PAYLOAD}/*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateDirectory "$SMPROGRAMS\LinguaTR 9"
  CreateShortcut "$SMPROGRAMS\LinguaTR 9\LinguaTR.lnk" "$INSTDIR\pythonw.exe" '-B "$INSTDIR\main.py"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\LinguaTR9Beta" "DisplayName" "LinguaTR ${APP_VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\LinguaTR9Beta" "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\LinguaTR9Beta" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
  SetOutPath "$TEMP"
  !include "${UNINSTALL_FILES}"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$SMPROGRAMS\LinguaTR 9\LinguaTR.lnk"
  RMDir "$SMPROGRAMS\LinguaTR 9"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\LinguaTR9Beta"
SectionEnd
