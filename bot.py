#!/usr/bin/env python3
"""
Telegram Bot → YouTube Shorts Automasi
Kirim: link Instagram/TikTok/dll, title, tags → auto upload ke YouTube Shorts
"""

import os
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, ConversationHandler, CallbackQueryHandler
)
from downloader import download_video
from processor import process_video_for_shorts
from uploader import upload_to_youtube
from config import TELEGRAM_TOKEN, ALLOWED_USER_IDS
import tempfile
import shutil

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# States untuk ConversationHandler
WAITING_LINK, WAITING_TITLE, WAITING_TAGS, CONFIRM = range(4)

# Temporary storage per user
user_data_store = {}


def is_authorized(user_id: int) -> bool:
    """Cek apakah user diizinkan menggunakan bot"""
    if not ALLOWED_USER_IDS:
        return True  # Jika kosong, semua diizinkan
    return user_id in ALLOWED_USER_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler /start"""
    user = update.effective_user
    if not is_authorized(user.id):
        await update.message.reply_text("❌ Kamu tidak diizinkan menggunakan bot ini.")
        return

    await update.message.reply_text(
        f"👋 Halo *{user.first_name}*!\n\n"
        "🤖 *Bot Auto Upload YouTube Shorts*\n\n"
        "Kirim video dari Instagram, TikTok, atau platform lain ke YouTube Shorts secara otomatis.\n\n"
        "📋 *Cara pakai:*\n"
        "Ketik /upload untuk memulai\n\n"
        "ℹ️ Ketik /help untuk bantuan lebih lanjut.",
        parse_mode="Markdown"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler /help"""
    await update.message.reply_text(
        "📖 *Panduan Penggunaan*\n\n"
        "1️⃣ Ketik /upload\n"
        "2️⃣ Kirim *link* video (Instagram Reels, TikTok, dll)\n"
        "3️⃣ Kirim *judul* video untuk YouTube\n"
        "4️⃣ Kirim *tags* (pisahkan dengan koma)\n"
        "5️⃣ Konfirmasi → video diproses & diupload otomatis!\n\n"
        "✅ *Platform yang didukung:*\n"
        "• Instagram Reels\n"
        "• TikTok\n"
        "• Facebook Reels\n"
        "• Twitter/X Video\n"
        "• YouTube (reupload)\n\n"
        "⚡ *Commands:*\n"
        "/upload - Mulai upload baru\n"
        "/cancel - Batalkan proses\n"
        "/status - Cek status antrian",
        parse_mode="Markdown"
    )


async def upload_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mulai proses upload - minta link"""
    user = update.effective_user
    if not is_authorized(user.id):
        await update.message.reply_text("❌ Tidak diizinkan.")
        return ConversationHandler.END

    await update.message.reply_text(
        "🔗 *Langkah 1/3: Kirim Link Video*\n\n"
        "Kirim link video dari Instagram, TikTok, atau platform lain.\n\n"
        "Contoh:\n`https://www.instagram.com/reel/xxxxx/`\n\n"
        "Ketik /cancel untuk membatalkan.",
        parse_mode="Markdown"
    )
    return WAITING_LINK


async def receive_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Terima link video"""
    user_id = update.effective_user.id
    link = update.message.text.strip()

    # Validasi link dasar
    if not link.startswith("http"):
        await update.message.reply_text(
            "❌ Link tidak valid. Pastikan link dimulai dengan `http://` atau `https://`",
            parse_mode="Markdown"
        )
        return WAITING_LINK

    user_data_store[user_id] = {"link": link}

    await update.message.reply_text(
        "✅ Link diterima!\n\n"
        "🎬 *Langkah 2/3: Kirim Judul Video*\n\n"
        "Tulis judul yang menarik untuk YouTube Shorts kamu.\n"
        "Maksimal 100 karakter.\n\n"
        "Contoh: `Tutorial Masak Nasi Goreng 5 Menit #shorts`",
        parse_mode="Markdown"
    )
    return WAITING_TITLE


async def receive_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Terima judul video"""
    user_id = update.effective_user.id
    title = update.message.text.strip()

    if len(title) > 100:
        await update.message.reply_text(
            f"⚠️ Judul terlalu panjang ({len(title)} karakter). Maksimal 100 karakter.\n"
            "Silakan kirim judul yang lebih pendek."
        )
        return WAITING_TITLE

    user_data_store[user_id]["title"] = title

    await update.message.reply_text(
        "✅ Judul diterima!\n\n"
        "🏷️ *Langkah 3/3: Kirim Tags*\n\n"
        "Tulis tags dipisahkan dengan koma.\n\n"
        "Contoh: `masak, resep, nasi goreng, shorts, viral`\n\n"
        "Atau ketik `skip` untuk melewati tags.",
        parse_mode="Markdown"
    )
    return WAITING_TAGS


async def receive_tags(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Terima tags dan tampilkan konfirmasi"""
    user_id = update.effective_user.id
    tags_text = update.message.text.strip()

    if tags_text.lower() == "skip":
        tags = []
    else:
        tags = [tag.strip() for tag in tags_text.split(",") if tag.strip()]

    user_data_store[user_id]["tags"] = tags

    data = user_data_store[user_id]
    tags_display = ", ".join(tags) if tags else "_(tidak ada)_"

    keyboard = [
        [
            InlineKeyboardButton("✅ Upload Sekarang", callback_data="confirm_upload"),
            InlineKeyboardButton("❌ Batalkan", callback_data="cancel_upload"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "📋 *Konfirmasi Upload*\n\n"
        f"🔗 *Link:* `{data['link']}`\n"
        f"🎬 *Judul:* {data['title']}\n"
        f"🏷️ *Tags:* {tags_display}\n\n"
        "Lanjutkan upload?",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )
    return CONFIRM


async def confirm_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Proses upload setelah konfirmasi"""
    query = update.callback_query
    await query.answer()

    if query.data == "cancel_upload":
        await query.edit_message_text("❌ Upload dibatalkan.")
        return ConversationHandler.END

    user_id = update.effective_user.id
    data = user_data_store.get(user_id, {})

    if not data:
        await query.edit_message_text("❌ Data tidak ditemukan. Silakan mulai lagi dengan /upload")
        return ConversationHandler.END

    await query.edit_message_text(
        "⏳ *Memproses video...*\n\n"
        "🔄 Mengunduh video...",
        parse_mode="Markdown"
    )

    # Buat temporary directory
    tmp_dir = tempfile.mkdtemp()

    try:
        # Step 1: Download
        msg = await query.message.reply_text("📥 *[1/3]* Mengunduh video dari sumber...", parse_mode="Markdown")
        downloaded_path = await asyncio.get_event_loop().run_in_executor(
            None, download_video, data["link"], tmp_dir
        )

        if not downloaded_path:
            await msg.edit_text("❌ Gagal mengunduh video. Pastikan link valid dan bisa diakses.")
            return ConversationHandler.END

        # Step 2: Process
        await msg.edit_text("⚙️ *[2/3]* Memproses video untuk format Shorts...", parse_mode="Markdown")
        processed_path = await asyncio.get_event_loop().run_in_executor(
            None, process_video_for_shorts, downloaded_path, tmp_dir
        )

        if not processed_path:
            await msg.edit_text("❌ Gagal memproses video.")
            return ConversationHandler.END

        # Step 3: Upload
        await msg.edit_text("📤 *[3/3]* Mengupload ke YouTube Shorts...", parse_mode="Markdown")
        video_url = await asyncio.get_event_loop().run_in_executor(
            None, upload_to_youtube,
            processed_path, data["title"], data["tags"]
        )

        if video_url:
            await msg.edit_text(
                f"🎉 *Upload Berhasil!*\n\n"
                f"🎬 *Judul:* {data['title']}\n"
                f"🔗 *Link YouTube:* {video_url}\n\n"
                f"Video kamu sudah live di YouTube Shorts! 🚀",
                parse_mode="Markdown"
            )
        else:
            await msg.edit_text("❌ Gagal mengupload ke YouTube. Cek log untuk detail.")

    except Exception as e:
        logger.error(f"Error saat proses upload: {e}", exc_info=True)
        await query.message.reply_text(f"❌ Terjadi error: {str(e)}")

    finally:
        # Cleanup
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        user_data_store.pop(user_id, None)

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Batalkan proses"""
    user_id = update.effective_user.id
    user_data_store.pop(user_id, None)
    await update.message.reply_text(
        "❌ Proses dibatalkan.\n\nKetik /upload untuk memulai lagi."
    )
    return ConversationHandler.END


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cek status"""
    user_id = update.effective_user.id
    if user_id in user_data_store:
        data = user_data_store[user_id]
        await update.message.reply_text(
            f"📊 *Status Proses Aktif*\n\n"
            f"Link: `{data.get('link', '-')}`\n"
            f"Judul: {data.get('title', '-')}\n"
            f"Tags: {', '.join(data.get('tags', []))}\n",
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("✅ Tidak ada proses yang sedang berjalan.\n\nKetik /upload untuk memulai.")


def main():
    """Jalankan bot"""
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Conversation handler untuk proses upload
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("upload", upload_start)],
        states={
            WAITING_LINK: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_link)],
            WAITING_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_title)],
            WAITING_TAGS: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_tags)],
            CONFIRM: [CallbackQueryHandler(confirm_upload)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(conv_handler)

    logger.info("🤖 Bot dimulai...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
