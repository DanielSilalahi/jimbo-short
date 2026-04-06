"""
Downloader Module
Mengunduh video dari Instagram, TikTok, dan platform lain menggunakan yt-dlp
"""

import os
import logging
import yt_dlp
from config import YTDLP_FORMAT

logger = logging.getLogger(__name__)


def download_video(url: str, output_dir: str) -> str | None:
    """
    Download video dari URL menggunakan yt-dlp
    
    Args:
        url: URL video (Instagram, TikTok, dll)
        output_dir: Direktori output untuk menyimpan video
    
    Returns:
        Path file video yang didownload, atau None jika gagal
    """
    output_template = os.path.join(output_dir, "%(id)s.%(ext)s")

    ydl_opts = {
        "format": YTDLP_FORMAT,
        "outtmpl": output_template,
        "quiet": False,
        "no_warnings": False,
        "noplaylist": True,  # Hanya download 1 video, bukan playlist
        "merge_output_format": "mp4",
        
        # Cookies untuk Instagram (diperlukan jika video privat/login required)
        # "cookiefile": "instagram_cookies.txt",  # Uncomment jika perlu
        
        # Header agar tidak diblokir
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        },

        # Retry jika gagal
        "retries": 3,
        "fragment_retries": 3,
    }

    try:
        logger.info(f"Mulai download: {url}")
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info dulu untuk dapat filename
            info = ydl.extract_info(url, download=True)
            
            if info is None:
                logger.error("Gagal extract info video")
                return None

            # Dapatkan path file yang didownload
            filename = ydl.prepare_filename(info)
            
            # Pastikan ekstensi mp4
            if not filename.endswith(".mp4"):
                base = os.path.splitext(filename)[0]
                filename = base + ".mp4"

            if os.path.exists(filename):
                size_mb = os.path.getsize(filename) / (1024 * 1024)
                logger.info(f"Download berhasil: {filename} ({size_mb:.1f} MB)")
                return filename
            
            # Cari file mp4 di output_dir jika filename tidak ditemukan
            for f in os.listdir(output_dir):
                if f.endswith(".mp4"):
                    full_path = os.path.join(output_dir, f)
                    logger.info(f"File ditemukan: {full_path}")
                    return full_path

            logger.error("File hasil download tidak ditemukan")
            return None

    except yt_dlp.utils.DownloadError as e:
        logger.error(f"yt-dlp DownloadError: {e}")
        return None
    except Exception as e:
        logger.error(f"Error tak terduga saat download: {e}", exc_info=True)
        return None


def get_video_info(url: str) -> dict | None:
    """
    Dapatkan informasi video tanpa mendownload
    
    Returns:
        Dict berisi info video (title, duration, thumbnail, dll)
    """
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "title": info.get("title", ""),
                "duration": info.get("duration", 0),
                "uploader": info.get("uploader", ""),
                "thumbnail": info.get("thumbnail", ""),
                "platform": info.get("extractor_key", ""),
            }
    except Exception as e:
        logger.error(f"Gagal mendapatkan info video: {e}")
        return None
