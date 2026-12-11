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
    if not token:
        raise RuntimeError("BOT_TOKEN environment variable is missing")

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    logger.info("BlackGram Numbers bot is starting")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
