import os
import asyncio
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from aiohttp import web

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

TOKEN = os.getenv("BOT_TOKEN")
PORT = int(os.getenv("PORT", 10000))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    await update.message.reply_text(
        f"Magnus Pro Bot Active! 🚀\n\n"
        f"Your Chat ID: {chat_id}"
    ) 

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Magnus Bot is online! 🚀"
    )

async def health(request):
    return web.Response(text="Magnus Bot is running!")

async def telegram_webhook(request):
    app = request.app["telegram_app"]

    try:
        data = await request.json()
        update = Update.de_json(data, app.bot)
        await app.process_update(update)
        return web.Response(text="OK")
    except Exception:
        logging.exception("Webhook error")
        return web.Response(status=500, text="Error")

async def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN environment variable is missing")

    render_url = os.getenv("RENDER_EXTERNAL_URL")

    if not render_url:
        raise ValueError("RENDER_EXTERNAL_URL is missing")

    telegram_app = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    telegram_app.add_handler(CommandHandler("start", start))
    telegram_app.add_handler(CommandHandler("help", help_command))

    await telegram_app.initialize()
    await telegram_app.start()

    webhook_url = render_url.rstrip("/") + "/webhook"

    await telegram_app.bot.set_webhook(
        url=webhook_url
    )

    server = web.Application()
    server["telegram_app"] = telegram_app

    server.router.add_get("/", health)
    server.router.add_post("/webhook", telegram_webhook)

    runner = web.AppRunner(server)
    await runner.setup()

    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()

    logging.info("Magnus Bot Webhook started!")

    try:
        await asyncio.Event().wait()
    finally:
        await runner.cleanup()
        await telegram_app.stop()
        await telegram_app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
