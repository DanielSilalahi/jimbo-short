@echo off
title Setup YouTube OAuth2

echo.
echo =========================================
echo   Setup YouTube OAuth2
echo   Jalankan ini SEKALI sebelum pakai bot
echo =========================================
echo.

if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment tidak ditemukan!
    echo Jalankan install.bat terlebih dahulu.
    pause
    exit /b 1
)

if not exist "client_secrets.json" (
    echo ERROR: File client_secrets.json tidak ditemukan!
    echo.
    echo Cara mendapatkannya:
    echo 1. Buka https://console.cloud.google.com
    echo 2. Buat project baru
    echo 3. Aktifkan YouTube Data API v3
    echo 4. Buat OAuth 2.0 Client ID ^(Desktop app^)
    echo 5. Download JSON, rename jadi client_secrets.json
    echo 6. Taruh di folder yang sama dengan file ini
    echo.
    pause
    exit /b 1
)

echo File client_secrets.json ditemukan.
echo.
echo Browser akan terbuka untuk login ke akun Google/YouTube.
echo Setelah login berhasil, token disimpan otomatis.
echo.
call venv\Scripts\activate.bat
python setup_youtube_auth.py

echo.
pause
