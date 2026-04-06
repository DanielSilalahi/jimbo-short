# 🤖 Telegram → YouTube Shorts Bot (Windows)

Bot automasi untuk upload video dari Instagram/TikTok ke YouTube Shorts via Telegram.

---

## ✅ Yang Dibutuhkan

- Windows 10/11
- [Python 3.10+](https://www.python.org/downloads/) — **centang "Add to PATH" saat install!**
- [FFmpeg](https://www.gyan.dev/ffmpeg/builds/) — untuk proses video
- Token Bot Telegram (dari @BotFather)
- Akun Google + Google Cloud Console

---

## 🚀 Cara Install (3 Langkah)

### Langkah 1 — Install Python & FFmpeg

**Python:**
1. Download dari https://www.python.org/downloads/
2. Saat install, **centang ✅ "Add Python to PATH"**
3. Klik Install Now

**FFmpeg:**
- Cara mudah: jalankan `install_ffmpeg.bat` (butuh winget/Windows 11)
- Atau manual: https://www.gyan.dev/ffmpeg/builds/ → download `ffmpeg-release-essentials.zip` → extract ke `C:\ffmpeg` → tambah `C:\ffmpeg\bin` ke PATH

---

### Langkah 2 — Install Bot

Double-click **`install.bat`** → tunggu sampai selesai.

---

### Langkah 3 — Konfigurasi

#### A. Buat Bot Telegram
1. Buka Telegram → cari **@BotFather**
2. Ketik `/newbot` → ikuti instruksi
3. Copy **token** yang diberikan

#### B. Cari ID Telegram kamu
1. Chat ke **@userinfobot** di Telegram
2. Kirim `/start` → kamu dapat ID berupa angka

#### C. Setup YouTube API
1. Buka https://console.cloud.google.com
2. Klik **"New Project"** → beri nama → Create
3. Di menu kiri: **APIs & Services → Library**
4. Cari **"YouTube Data API v3"** → Enable
5. **APIs & Services → OAuth consent screen**
   - User Type: External → Create
   - Isi App name (bebas), User support email
   - Developer contact email → Save
   - Scopes: klik "Add or Remove Scopes" → cari `youtube.upload` → tambahkan
   - Test users: tambahkan email Google/YouTube kamu → Save
6. **APIs & Services → Credentials**
   - Create Credentials → OAuth 2.0 Client ID
   - Application type: **Desktop app**
   - Nama bebas → Create
   - Klik **⬇ Download JSON**
   - **Rename file jadi `client_secrets.json`**
   - **Taruh di folder bot ini (sama dengan `bot.py`)**

#### D. Edit file konfigurasi
1. Buka `Notepad` → File → Open → pilih file `.env`
   > Jika tidak terlihat, pilih "All Files" di dropdown tipe file
2. Isi:
```
TELEGRAM_TOKEN=token_dari_botfather
ALLOWED_USER_IDS=id_telegram_kamu
```
3. Simpan

---

## 🔐 Setup Login YouTube (SEKALI SAJA)

Double-click **`setup_youtube_auth.bat`**

Browser akan terbuka → login dengan akun Google/YouTube kamu → izinkan akses → selesai!

Token disimpan otomatis sebagai `youtube_token.json`. Tidak perlu login lagi.

---

## ▶️ Jalankan Bot

Double-click **`run_bot.bat`**

Jaga jendela ini tetap terbuka selama ingin bot berjalan.

---

## 📱 Cara Pakai di Telegram

```
/upload
→ Kirim link:    https://www.instagram.com/reel/xxxxx/
→ Kirim judul:   Resep Nasi Goreng Viral
→ Kirim tags:    masak, resep, viral, shorts
→ Klik tombol:   ✅ Upload Sekarang
→ Tunggu...
→ Bot kirim link YouTube Shorts! 🎉
```

**Commands:**
- `/start` — Halaman utama
- `/upload` — Mulai upload baru
- `/cancel` — Batalkan proses
- `/status` — Cek proses aktif
- `/help` — Bantuan

---

## 🗂️ Struktur File

```
telegram-yt-bot-windows\
├── bot.py                    ← Bot utama
├── downloader.py             ← Download video
├── processor.py              ← Proses video (FFmpeg)
├── uploader.py               ← Upload ke YouTube
├── config.py                 ← Baca konfigurasi
├── setup_youtube_auth.py     ← Login YouTube
│
├── install.bat               ← ▶ Install (jalankan pertama)
├── install_ffmpeg.bat        ← ▶ Install FFmpeg otomatis
├── setup_youtube_auth.bat    ← ▶ Login YouTube (sekali saja)
├── run_bot.bat               ← ▶ Jalankan bot
│
├── requirements.txt          ← Daftar packages Python
├── .env.example              ← Template konfigurasi
├── .env                      ← Konfigurasi kamu (buat dari .env.example)
└── client_secrets.json       ← ← Taruh file ini dari Google Cloud
```

---

## ❓ Troubleshooting

**`python` tidak dikenal di CMD:**
→ Reinstall Python, centang "Add Python to PATH"

**FFmpeg tidak ditemukan:**
→ Jalankan `install_ffmpeg.bat` atau install manual, lalu restart CMD

**Bot tidak merespons di Telegram:**
→ Cek apakah `run_bot.bat` masih terbuka dan tidak ada error merah

**Gagal download Instagram:**
→ Update yt-dlp: buka CMD di folder bot → `venv\Scripts\activate` → `pip install -U yt-dlp`

**Error "client_secrets.json not found":**
→ Pastikan file dari Google Cloud sudah di-rename jadi `client_secrets.json` dan ada di folder bot

**YouTube quota exceeded:**
→ API gratis punya kuota 10.000 unit/hari (~6 video). Tunggu reset jam 08.00 WIB atau buat project Google Cloud baru.
