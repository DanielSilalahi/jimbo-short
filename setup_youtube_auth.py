#!/usr/bin/env python3
"""
Script untuk setup OAuth YouTube pertama kali.
Jalankan ini SEKALI sebelum menjalankan bot:
  python setup_youtube_auth.py
"""

import os
import sys
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading

def setup_auth():
    print("=" * 50)
    print("  Setup YouTube OAuth2")
    print("=" * 50)

    # Cek file credentials
    if not os.path.exists("client_secrets.json"):
        print("\n❌ File 'client_secrets.json' tidak ditemukan!")
        print("\nLangkah-langkah mendapatkan credentials:")
        print("1. Buka https://console.cloud.google.com")
        print("2. Buat project baru atau pilih yang sudah ada")
        print("3. Aktifkan 'YouTube Data API v3'")
        print("4. Buat credentials: OAuth 2.0 Client ID")
        print("   - Application type: Desktop app")
        print("5. Download JSON → simpan sebagai 'client_secrets.json'")
        print("   di folder yang sama dengan bot ini")
        sys.exit(1)

    print("\n✅ File credentials ditemukan!")
    print("\n🔐 Memulai proses OAuth2...")
    print("Browser akan terbuka untuk login ke akun YouTube/Google kamu.\n")

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from config import YOUTUBE_TOKEN_FILE

        SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secrets.json", SCOPES
        )
        creds = flow.run_local_server(
            port=8080,
            prompt="consent",
            access_type="offline"
        )

        with open(YOUTUBE_TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

        print(f"\n✅ Berhasil! Token disimpan di: {YOUTUBE_TOKEN_FILE}")
        print("\n🚀 Sekarang kamu bisa menjalankan bot dengan: python bot.py")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    setup_auth()
