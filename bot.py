"""
bot.py ─ Bot Telegram "Beli Sore Jual Pagi"
Scan otomatis tiap Senin–Jumat jam 15.45 WIB
Deploy gratis di Render / Railway / VPS
"""

import os
import asyncio
import logging
from datetime import datetime

import pytz
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from scanner import scan_saham_murah, format_pesan

# ── Setup ─────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN       = os.environ.get("BOT_TOKEN", "GANTI_DENGAN_TOKEN_BOT_KAMU")
SUBSCRIBERS_FILE = "subscribers.txt"
WIB             = pytz.timezone("Asia/Jakarta")

# ── Manajemen subscriber ──────────────────────────────────────

def load_subscribers() -> set[str]:
    if not os.path.exists(SUBSCRIBERS_FILE):
        return set()
    with open(SUBSCRIBERS_FILE) as f:
        return {line.strip() for line in f if line.strip()}

def save_subscribers(subs: set[str]):
    with open(SUBSCRIBERS_FILE, "w") as f:
        f.write("\n".join(subs))

def tambah_subscriber(chat_id: str):
    s = load_subscribers()
    s.add(chat_id)
    save_subscribers(s)

def hapus_subscriber(chat_id: str):
    s = load_subscribers()
    s.discard(chat_id)
    save_subscribers(s)

# ── Command handlers ──────────────────────────────────────────

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    tambah_subscriber(chat_id)
    await update.message.reply_text(
        "🚀 *Bot Saham Gocap aktif\\!*\n\n"
        "Kamu akan dapat notifikasi setiap *Senin–Jumat jam 15\\.45 WIB*\\.\n\n"
        "📋 *Kriteria screening:*\n"
        "• Harga saham < Rp 1\\.000\n"
        "• Turun > 2% hari ini\n"
        "• RSI 14 < 35 \\(oversold\\)\n\n"
        "📌 *Perintah:*\n"
        "/scan \\— scan manual sekarang\n"
        "/stop \\— berhenti dari notifikasi\n"
        "/help \\— panduan lengkap\n\n"
        "⚠️ _Bukan rekomendasi investasi\\. DYOR\\!_",
        parse_mode="MarkdownV2",
    )


async def cmd_stop(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    hapus_subscriber(str(update.effective_chat.id))
    await update.message.reply_text(
        "❌ Kamu sudah berhenti dari notifikasi\\.\n"
        "Ketik /start kapan saja untuk daftar lagi\\.",
        parse_mode="MarkdownV2",
    )


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *Panduan Bot Saham Gocap*\n\n"
        "*Strategi Beli Sore Jual Pagi:*\n"
        "Beli saham saat sore hari yang kena tekanan jual berlebihan "
        "\\(RSI oversold\\), lalu jual saat pembukaan pagi berikutnya "
        "ketika ada rebound\\.\n\n"
        "*Kriteria Screening:*\n"
        "✅ Harga < Rp 1\\.000 \\(saham gocap\\)\n"
        "✅ Turun > 2% dari harga kemarin\n"
        "✅ RSI 14 < 35 \\(kondisi jenuh jual\\)\n\n"
        "*Kekuatan Sinyal:*\n"
        "🔥 KUAT \\— RSI sangat rendah \\+ penurunan besar\n"
        "⚡ SEDANG \\— dua kriteria terpenuhi\n"
        "📊 LEMAH \\— baru memenuhi syarat minimum\n\n"
        "*Waktu Scan:* Senin–Jumat, 15\\.45 WIB\n\n"
        "⚠️ _Tidak ada jaminan profit\\. Selalu pasang stop\\-loss\\!_",
        parse_mode="MarkdownV2",
    )


async def cmd_scan(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 Sedang scan… tunggu 30–60 detik ya\\.", parse_mode="MarkdownV2")
    try:
        hasil  = await asyncio.get_event_loop().run_in_executor(None, scan_saham_murah)
        pesan  = format_pesan(hasil)
        await update.message.reply_text(pesan, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Error scan manual: {e}")
        await update.message.reply_text(f"❌ Error: {e}")


# ── Broadcast terjadwal ───────────────────────────────────────

async def broadcast(app: Application):
    logger.info("▶ Broadcast terjadwal dimulai…")
    try:
        hasil = await asyncio.get_event_loop().run_in_executor(None, scan_saham_murah)
        pesan = format_pesan(hasil)
        subs  = load_subscribers()
        logger.info(f"Kirim ke {len(subs)} subscriber")
        for chat_id in subs:
            try:
                await app.bot.send_message(chat_id, pesan, parse_mode="Markdown")
                await asyncio.sleep(0.05)
            except Exception as e:
                logger.warning(f"Gagal kirim ke {chat_id}: {e}")
    except Exception as e:
        logger.error(f"Error broadcast: {e}")


# ── Main ──────────────────────────────────────────────────────

def main():
    if BOT_TOKEN == "GANTI_DENGAN_TOKEN_BOT_KAMU":
        raise ValueError("❌ Set variabel BOT_TOKEN terlebih dahulu!")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("stop",  cmd_stop))
    app.add_handler(CommandHandler("help",  cmd_help))
    app.add_handler(CommandHandler("scan",  cmd_scan))

    # Scheduler ─ setiap Senin–Jumat jam 15.45 WIB
    scheduler = AsyncIOScheduler(timezone=WIB)
    scheduler.add_job(
        broadcast,
        trigger="cron",
        day_of_week="mon-fri",
        hour=15, minute=45,
        args=[app],
    )
    scheduler.start()

    logger.info("✅ Bot berjalan… tekan Ctrl+C untuk stop.")
    app.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
