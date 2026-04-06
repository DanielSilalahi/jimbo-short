"""
YouTube Uploader Module
Upload video ke YouTube Shorts menggunakan YouTube Data API v3
"""

import os
import logging
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from config import (
    YOUTUBE_TOKEN_FILE,
    YOUTUBE_CREDENTIALS_FILE,
    DEFAULT_PRIVACY,
    DEFAULT_CATEGORY_ID,
    DEFAULT_DESCRIPTION,
)

logger = logging.getLogger(__name__)

# Scope yang dibutuhkan untuk upload
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def get_youtube_service():
    """
    Buat YouTube service dengan OAuth2
    Saat pertama kali dijalankan, akan membuka browser untuk login.
    Token disimpan di youtube_token.json untuk penggunaan berikutnya.
    """
    creds = None

    # Load token yang sudah ada
    if os.path.exists(YOUTUBE_TOKEN_FILE):
        try:
            creds = Credentials.from_authorized_user_file(YOUTUBE_TOKEN_FILE, SCOPES)
        except Exception as e:
            logger.warning(f"Gagal load token: {e}")
            creds = None

    # Refresh atau buat token baru
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                logger.info("Token berhasil di-refresh")
            except Exception as e:
                logger.warning(f"Gagal refresh token: {e}")
                creds = None

        if not creds:
            if not os.path.exists(YOUTUBE_CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"File credentials tidak ditemukan: {YOUTUBE_CREDENTIALS_FILE}\n"
                    "Download dari Google Cloud Console dan simpan sebagai 'client_secrets.json'"
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                YOUTUBE_CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=8080)
            logger.info("OAuth2 berhasil, token baru dibuat")

        # Simpan token
        with open(YOUTUBE_TOKEN_FILE, "w") as token_file:
            token_file.write(creds.to_json())
        logger.info(f"Token disimpan ke {YOUTUBE_TOKEN_FILE}")

    return build("youtube", "v3", credentials=creds)


def upload_to_youtube(
    video_path: str,
    title: str,
    tags: list[str],
    description: str = None,
    privacy: str = None,
    category_id: str = None,
) -> str | None:
    """
    Upload video ke YouTube Shorts
    
    Args:
        video_path: Path file video yang akan diupload
        title: Judul video
        tags: List tags
        description: Deskripsi video (opsional)
        privacy: public/private/unlisted
        category_id: ID kategori YouTube
    
    Returns:
        URL video YouTube jika berhasil, None jika gagal
    """
    if not os.path.exists(video_path):
        logger.error(f"File tidak ditemukan: {video_path}")
        return None

    # Default values
    if description is None:
        description = DEFAULT_DESCRIPTION
    if privacy is None:
        privacy = DEFAULT_PRIVACY
    if category_id is None:
        category_id = DEFAULT_CATEGORY_ID

    # Tambahkan #shorts ke judul dan tags jika belum ada
    if "#shorts" not in title.lower():
        title = f"{title} #shorts"

    if "shorts" not in [t.lower() for t in tags]:
        tags.append("shorts")

    # Tambahkan #Shorts ke deskripsi untuk trigger Shorts algorithm
    if "#Shorts" not in description and "#shorts" not in description:
        description = f"{description}\n\n#Shorts"

    body = {
        "snippet": {
            "title": title[:100],  # Maksimal 100 karakter
            "description": description[:5000],  # Maksimal 5000 karakter
            "tags": tags[:500],  # Maksimal 500 tags
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    try:
        logger.info(f"Menghubungkan ke YouTube API...")
        youtube = get_youtube_service()

        media = MediaFileUpload(
            video_path,
            mimetype="video/mp4",
            resumable=True,  # Resumable upload untuk file besar
            chunksize=1024 * 1024 * 5,  # 5MB per chunk
        )

        logger.info(f"Mulai upload: {title}")
        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media,
        )

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                logger.info(f"Upload progress: {progress}%")

        if response and "id" in response:
            video_id = response["id"]
            video_url = f"https://www.youtube.com/shorts/{video_id}"
            logger.info(f"Upload berhasil! URL: {video_url}")
            return video_url
        else:
            logger.error(f"Upload selesai tapi tidak ada video ID: {response}")
            return None

    except HttpError as e:
        error_content = json.loads(e.content.decode())
        error_msg = error_content.get("error", {}).get("message", str(e))
        logger.error(f"YouTube API HttpError: {error_msg}")
        return None
    except FileNotFoundError as e:
        logger.error(str(e))
        return None
    except Exception as e:
        logger.error(f"Error saat upload: {e}", exc_info=True)
        return None
