@echo off
title Install - Telegram YouTube Shorts Bot

echo.
echo =========================================
echo   Install Telegram YouTube Shorts Bot
echo   Versi Windows
echo =========================================
echo.

:: Cek Python
echo [1/5] Mengecek Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Python tidak ditemukan!
    echo.
    echo Silakan install Python dulu:
    echo https://www.python.org/downloads/
    echo.
    echo PENTING: Centang "Add Python to PATH" saat install!
    echo.
    pause
    exit /b 1
)
python --version
echo OK - Python ditemukan!
echo.

:: Cek pip
echo [2/5] Mengecek pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip tidak ditemukan! Reinstall Python dengan opsi pip.
    pause
    exit /b 1
)
echo OK - pip ditemukan!
echo.

:: Buat virtual environment
echo [3/5] Membuat virtual environment...
if not exist "venv" (
    python -m venv venv
    echo OK - Virtual environment dibuat!
) else (
    echo OK - Virtual environment sudah ada, dilewati.
)
echo.

:: Install packages
echo [4/5] Install Python packages...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Gagal install packages!
    pause
    exit /b 1
)
echo OK - Semua packages terinstall!
echo.

:: Cek FFmpeg
echo [5/5] Mengecek FFmpeg...
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo PERHATIAN: FFmpeg tidak ditemukan!
    echo Jalankan install_ffmpeg.bat untuk install otomatis.
    echo Atau download manual: https://www.gyan.dev/ffmpeg/builds/
    echo.
) else (
    echo OK - FFmpeg ditemukan!
)
echo.

:: Setup file .env
if not exist ".env" (
    copy .env.example .env >nul
    echo INFO: File .env dibuat dari template
) else (
    echo OK - File .env sudah ada
)
echo.

echo =========================================
echo   Instalasi selesai!
echo.
echo   LANGKAH SELANJUTNYA:
echo.
echo   1. Edit file .env dengan notepad:
echo      notepad .env
echo.
echo   2. Taruh client_secrets.json di folder ini
echo      (dari Google Cloud Console)
echo.
echo   3. Setup login YouTube ^(SEKALI SAJA^):
echo      klik 2x setup_youtube_auth.bat
echo.
echo   4. Jalankan bot:
echo      klik 2x run_bot.bat
echo =========================================
echo.
pause
