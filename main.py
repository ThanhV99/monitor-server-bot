import asyncio
import psutil
import requests
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from dotenv import load_dotenv
import os

load_dotenv()

# --- CẤU HÌNH ---
TOKEN = os.getenv("BOT_TOKEN")
URL_CHECK = os.getenv("URL_CHECK")
MY_CHAT_ID = os.getenv("GROUP_ID")
SERVER_NAME = os.getenv("SERVER_NAME")

# Thiết lập log để debug nếu cần
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Hàm lấy thông số hệ thống
def get_sys_report():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    try:
        res = requests.get(URL_CHECK, timeout=10)
        if res.status_code == 200:
            data = res.json() 
            web_status = data
        else:
            web_status = f"⚠️ Lỗi: {res.status_code}"
    except Exception:
        web_status = f"🚨 Offline"

    # Sử dụng thẻ <b> để in đậm trong HTML
    return (f"🖥 <b>Server:</b> {SERVER_NAME}\n"
            f"🌐 <b>Web:</b> {web_status}\n"
            f"⚡ <b>CPU:</b> {cpu}%\n"
            f"📟 <b>RAM:</b> {ram}%\n"
            f"💾 <b>Disk:</b> {disk}%")

# Lệnh /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🤖 Bot đã kết nối với {SERVER_NAME}. Gõ /check để xem trạng thái.")

# Lệnh /check
async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    report = get_sys_report()
    await update.message.reply_html(report)

# Hàm chạy ngầm tự động kiểm tra mỗi 5 phút
async def callback_auto_check(context: ContextTypes.DEFAULT_TYPE):
    ram = psutil.virtual_memory().percent
    if ram > 90:
        await context.bot.send_message(chat_id=MY_CHAT_ID, text=f"🚨 *CẢNH BÁO:* RAM trên {SERVER_NAME} đã chạm mức {ram}%!", parse_mode="Markdown")

async def main():
    # Khởi tạo bot
    app = Application.builder().token(TOKEN).build()

    # Đăng ký lệnh
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check", check))

    # Lịch chạy ngầm (300 giây = 5 phút)
    app.job_queue.run_repeating(callback_auto_check, interval=300, first=10)

    print(f"Bot đang chạy trên {SERVER_NAME}...")
    await app.run_polling()

if __name__ == "__main__":
    import nest_asyncio
    nest_asyncio.apply()
    asyncio.run(main())