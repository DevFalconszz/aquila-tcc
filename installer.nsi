!define PRODUCT_NAME "Aquila IA"
!define PRODUCT_VERSION "1.1.0"
!define PRODUCT_PUBLISHER "Patrick Vagetti"
!define PRODUCT_WEB_SITE "https://github.com/DevFalconszz/aquila-tcc"
!define PRODUCT_DIR "$PROGRAMFILES64\AquilaIA"

Name "${PRODUCT_NAME} ${PRODUCT_VERSION}"
OutFile "AquilaIA_Setup.exe"
InstallDir "${PRODUCT_DIR}"
RequestExecutionLevel admin

Section "Install"
    SetOutPath "$INSTDIR"
    File /r "windows\*.py"
    File "auto_update.py"
    File "annotate.py"
    File /r ".opencode\agents\aquila-windows.md"
    File "opencode.jsonc"
    File "start.bat"

    CreateShortCut "$DESKTOP\Aquila IA.lnk" "$INSTDIR\start.bat" "" "$INSTDIR\icon.ico"
    CreateDirectory "$SMPROGRAMS\Aquila IA"
    CreateShortCut "$SMPROGRAMS\Aquila IA\Aquila IA.lnk" "$INSTDIR\start.bat"
    CreateShortCut "$SMPROGRAMS\Aquila IA\Desinstalar.lnk" "$INSTDIR\uninstall.exe"

    WriteUninstaller "$INSTDIR\uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}" "DisplayName" "${PRODUCT_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}" "UninstallString" "$INSTDIR\uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}" "DisplayVersion" "${PRODUCT_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}" "Publisher" "${PRODUCT_PUBLISHER}"
SectionEnd

Section "Uninstall"
    Delete "$DESKTOP\Aquila IA.lnk"
    RMDir /r "$SMPROGRAMS\Aquila IA"
    RMDir /r "$INSTDIR"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${PRODUCT_NAME}"
SectionEnd
