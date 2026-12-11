import base64
import hashlib
import logging
import os

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

WELCOME = (
    "Добро пожаловать в BlackGram Numbers!\n\n"
    "Сервис готовится к запуску. Здесь будут доступны виртуальные номера "
    "только для регистрации в BlackGram.\n\n"
    "Выдача номеров и SMS-кодов пока отключена: сначала мы подключим "
    "проверенного провайдера и проверим получение SMS."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(WELCOME)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Команда /start показывает статус BlackGram Numbers. "
            "Выдача номеров станет доступна после подключения SMS-провайдера."
        )


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME")
    webhook_secret = os.getenv("WEBHOOK_SECRET")
    webhook_path = os.getenv("WEBHOOK_PATH", "blackgram-webhook")
    port = int(os.getenv("PORT", "10000"))

    if not token:
        raise RuntimeError("BOT_TOKEN environment variable is missing")
    if not hostname:
        raise RuntimeError("RENDER_EXTERNAL_HOSTNAME is missing; deploy this bot as a Render Web Service")
    if not webhook_secret:
        raise RuntimeError("WEBHOOK_SECRET environment variable is missing")
    # Render generates base64 secrets that may contain characters Telegram rejects.
    webhook_secret = base64.urlsafe_b64encode(
        hashlib.sha256(webhook_secret.encode("utf-8")).digest()
    ).decode("ascii").rstrip("=")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    logger.info("BlackGram Numbers webhook bot is starting")
    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path=webhook_path,
        webhook_url=f"https://{hostname}/{webhook_path}",
        secret_token=webhook_secret,
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=False,
    )


if __name__ == "__main__":
    main()
