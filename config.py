"""
Konfigurasi Bot
Isi semua variabel di bawah ini sebelum menjalankan bot
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── TELEGRAM ──────────────────────────────────────────────
# Dapatkan dari @BotFather di Telegram
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")

# User ID yang diizinkan (kosongkan [] untuk izinkan semua)
# Cara dapat user ID: chat ke @userinfobot
ALLOWED_USER_IDS_STR = os.getenv("ALLOWED_USER_IDS", "")
ALLOWED_USER_IDS = [
    int(uid.strip())
    for uid in ALLOWED_USER_IDS_STR.split(",")
    if uid.strip().isdigit()
]

# ── YOUTUBE ──────────────────────────────────────────────
# Dari Google Cloud Console
YOUTUBE_CLIENT_ID     = os.getenv("YOUTUBE_CLIENT_ID", "")
YOUTUBE_CLIENT_SECRET = os.getenv("YOUTUBE_CLIENT_SECRET", "")

# File token OAuth2 (dibuat otomatis saat first login)
YOUTUBE_TOKEN_FILE = os.getenv("YOUTUBE_TOKEN_FILE", "youtube_token.json")
YOUTUBE_CREDENTIALS_FILE = os.getenv("YOUTUBE_CREDENTIALS_FILE", "client_secrets.json")

# ── VIDEO SETTINGS ────────────────────────────────────────
# Resolusi target untuk YouTube Shorts (9:16)
VIDEO_WIDTH  = 1080
VIDEO_HEIGHT = 1920

# Maksimal durasi video dalam detik (Shorts max 60 detik)
MAX_DURATION_SECONDS = 60

# Kualitas download yt-dlp
YTDLP_FORMAT = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"

# ── UPLOAD SETTINGS ──────────────────────────────────────
# Default privacy: public, private, unlisted
DEFAULT_PRIVACY = os.getenv("DEFAULT_PRIVACY", "public")

# Kategori YouTube (22 = People & Blogs, 24 = Entertainment, 28 = Science & Tech)
DEFAULT_CATEGORY_ID = os.getenv("DEFAULT_CATEGORY_ID", "22")

# Default deskripsi jika tidak diisi
DEFAULT_DESCRIPTION = os.getenv(
    "DEFAULT_DESCRIPTION",
    "Video ini diupload otomatis via Bot.\n\n#shorts #viral"
)
