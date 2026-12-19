import os
import json
import asyncio
import urllib.request
import urllib.error

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
DAHL_KEY = os.getenv("DAHL_API_KEY")

MODEL = "MiniMaxAI/MiniMax-M2.7"

# ارتباط با هوش مصنوعی Dahl
def ask_ai(prompt):

    data = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "تو یک دستیار هوشمند فارسی زبان هستی. "
                    "همیشه فارسی روان و ساده صحبت کن."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False,
        "max_tokens": 1000
    }

    request = urllib.request.Request(
        "https://inference.dahl.global/v1/chat/completions",
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {DAHL_KEY}"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(
            response.read().decode("utf-8")
        )

    return result["choices"][0]["message"]["content"]


# دستور شروع
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "سلام! 🤖 من دستیار هوشمند تو هستم.\n"
        "با هوش مصنوعی Dahl کار می‌کنم.\n"
        "هر سؤالی داری بپرس!"
    )


# دریافت پیام و پاسخ هوشمند
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.message.text

    await update.message.reply_text("🤔 دارم فکر می‌کنم...")

    try:
        answer = await asyncio.to_thread(
            ask_ai, message
        )

        await update.message.reply_text(answer[:4000])

    except urllib.error.HTTPError as error:
        print("HTTP Error:", error.code)
        print(error.read().decode("utf-8", errors="replace"))

        await update.message.reply_text(
            "خطا در اتصال به سرویس هوش مصنوعی."
        )

    except Exception as error:
        print("Error:", error)

        await update.message.reply_text(
            "مشکلی در ارتباط با هوش مصنوعی پیش آمد."
        )


if not TOKEN:
    raise SystemExit("توکن تلگرام تنظیم نشده است!")

if not DAHL_KEY:
    raise SystemExit("سلام")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, chat)
)

print("ربات هوشمند Dahl روشن شد!")

app.run_polling()
