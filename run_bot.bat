@echo off
title Telegram YouTube Shorts Bot - Running

echo.
echo =========================================
echo   Telegram YouTube Shorts Bot
echo =========================================
echo.

if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment tidak ditemukan!
    echo Jalankan install.bat terlebih dahulu.
    pause
    exit /b 1
)

if not exist ".env" (
    echo ERROR: File .env tidak ditemukan!
    echo Jalankan install.bat dan isi konfigurasi terlebih dahulu.
    pause
    exit /b 1
)

if not exist "client_secrets.json" (
    echo PERHATIAN: client_secrets.json tidak ditemukan!
    echo Upload YouTube tidak akan berfungsi.
    echo Download dari Google Cloud Console dan taruh di folder ini.
    echo.
)

echo Memulai bot...
echo Tekan Ctrl+C untuk menghentikan bot
echo.
call venv\Scripts\activate.bat
python bot.py

echo.
echo Bot dihentikan.
pause
