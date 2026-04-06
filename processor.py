"""
Processor Module
Memproses video menjadi format YouTube Shorts (9:16, max 60 detik, 1080x1920)
"""

import os
import logging
import subprocess
import json
from config import VIDEO_WIDTH, VIDEO_HEIGHT, MAX_DURATION_SECONDS

logger = logging.getLogger(__name__)


def get_video_metadata(video_path: str) -> dict:
    """Ambil metadata video menggunakan ffprobe"""
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_streams",
        "-show_format",
        video_path
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        data = json.loads(result.stdout)
        
        video_stream = next(
            (s for s in data.get("streams", []) if s.get("codec_type") == "video"),
            {}
        )
        
        duration = float(data.get("format", {}).get("duration", 0))
        width = int(video_stream.get("width", 0))
        height = int(video_stream.get("height", 0))
        
        return {
            "duration": duration,
            "width": width,
            "height": height,
            "is_vertical": height > width,
        }
    except Exception as e:
        logger.error(f"Gagal membaca metadata: {e}")
        return {"duration": 0, "width": 0, "height": 0, "is_vertical": False}


def build_ffmpeg_filter(meta: dict) -> str:
    """
    Buat filter FFmpeg untuk konversi ke format Shorts (9:16)
    
    Logic:
    - Jika video sudah vertikal (9:16): hanya resize
    - Jika video horizontal (16:9): crop tengah lalu resize
    - Jika aspect ratio lain: padding dengan blur background
    """
    src_w = meta["width"]
    src_h = meta["height"]
    target_w = VIDEO_WIDTH    # 1080
    target_h = VIDEO_HEIGHT   # 1920

    if src_w == 0 or src_h == 0:
        # Fallback: resize saja
        return f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:black"

    src_ratio = src_w / src_h
    target_ratio = target_w / target_h  # 0.5625 (9:16)

    if abs(src_ratio - target_ratio) < 0.05:
        # Sudah 9:16 atau sangat dekat → langsung resize
        logger.info("Video sudah vertikal, hanya resize")
        return f"scale={target_w}:{target_h}"

    elif src_ratio > 1.0:
        # Video horizontal (landscape) → crop ke center vertikal
        logger.info("Video horizontal, crop ke center")
        # Crop: ambil bagian tengah dengan rasio 9:16
        crop_w = int(src_h * target_ratio)
        crop_h = src_h
        if crop_w > src_w:
            crop_w = src_w
            crop_h = int(src_w / target_ratio)
        x_offset = (src_w - crop_w) // 2
        y_offset = (src_h - crop_h) // 2
        return f"crop={crop_w}:{crop_h}:{x_offset}:{y_offset},scale={target_w}:{target_h}"

    else:
        # Video vertikal tapi rasio berbeda → padding dengan blur
        logger.info("Video vertikal dengan rasio berbeda, tambah padding blur")
        filter_complex = (
            f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=decrease[fg];"
            f"[0:v]scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
            f"crop={target_w}:{target_h},boxblur=20:20[bg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2"
        )
        return filter_complex


def process_video_for_shorts(input_path: str, output_dir: str) -> str | None:
    """
    Proses video menjadi format YouTube Shorts
    
    Args:
        input_path: Path video input
        output_dir: Direktori output
    
    Returns:
        Path file video yang sudah diproses, atau None jika gagal
    """
    if not os.path.exists(input_path):
        logger.error(f"File input tidak ditemukan: {input_path}")
        return None

    output_path = os.path.join(output_dir, "shorts_output.mp4")

    # Ambil metadata
    meta = get_video_metadata(input_path)
    logger.info(f"Metadata video: {meta}")

    # Potong jika lebih dari 60 detik
    duration_arg = []
    if meta["duration"] > MAX_DURATION_SECONDS:
        logger.info(f"Video terlalu panjang ({meta['duration']:.1f}s), dipotong ke {MAX_DURATION_SECONDS}s")
        duration_arg = ["-t", str(MAX_DURATION_SECONDS)]

    # Build filter
    video_filter = build_ffmpeg_filter(meta)

    # Tentukan apakah perlu filter_complex atau -vf
    use_filter_complex = "[bg][fg]overlay" in video_filter

    if use_filter_complex:
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
        ] + duration_arg + [
            "-filter_complex", video_filter,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            output_path
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-i", input_path,
        ] + duration_arg + [
            "-vf", video_filter,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            output_path
        ]

    try:
        logger.info(f"Menjalankan FFmpeg: {' '.join(cmd)}")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 menit timeout
        )

        if result.returncode != 0:
            logger.error(f"FFmpeg error:\n{result.stderr}")
            return None

        if os.path.exists(output_path):
            size_mb = os.path.getsize(output_path) / (1024 * 1024)
            logger.info(f"Video berhasil diproses: {output_path} ({size_mb:.1f} MB)")
            return output_path
        else:
            logger.error("Output file tidak ditemukan setelah FFmpeg")
            return None

    except subprocess.TimeoutExpired:
        logger.error("FFmpeg timeout (>5 menit)")
        return None
    except Exception as e:
        logger.error(f"Error saat proses FFmpeg: {e}", exc_info=True)
        return None
