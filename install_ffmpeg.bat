@echo off
title Install FFmpeg

echo.
echo =========================================
echo   Install FFmpeg untuk Windows
echo =========================================
echo.

:: Coba via winget
echo Mencoba install via winget...
winget --version >nul 2>&1
if %errorlevel% equ 0 (
    echo winget ditemukan, install FFmpeg...
    winget install --id Gyan.FFmpeg -e --silent
    if %errorlevel% equ 0 (
        echo.
        echo OK - FFmpeg berhasil diinstall via winget!
        echo Tutup dan buka kembali Command Prompt agar PATH terupdate.
        goto :success
    )
)

:: Coba via Chocolatey
echo Mencoba install via Chocolatey...
choco --version >nul 2>&1
if %errorlevel% equ 0 (
    echo Chocolatey ditemukan, install FFmpeg...
    choco install ffmpeg -y
    if %errorlevel% equ 0 (
        echo.
        echo OK - FFmpeg berhasil diinstall via Chocolatey!
        goto :success
    )
)

:: Manual
echo.
echo Install otomatis tidak berhasil.
echo Silakan install FFmpeg secara manual:
echo.
echo 1. Buka: https://www.gyan.dev/ffmpeg/builds/
echo 2. Download: ffmpeg-release-essentials.zip
echo 3. Extract ke C:\ffmpeg
echo 4. Tambah C:\ffmpeg\bin ke PATH:
echo    - Tekan Win+R, ketik: sysdm.cpl, Enter
echo    - Tab Advanced - Environment Variables
echo    - System variables - klik Path - Edit
echo    - Klik New - ketik: C:\ffmpeg\bin
echo    - OK semua - restart Command Prompt
echo.
pause
exit /b 1

:success
echo.
pause
