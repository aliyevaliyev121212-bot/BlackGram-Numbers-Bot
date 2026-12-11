import base64
import hashlib
import logging
import os

import httpx
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

REGIONS = {
    "r1": ("+1", "🇺🇸 +1"),
    "r222": ("+222", "🇲🇷 +222"),
    "r52": ("+52", "🇲🇽 +52"),
}

def region_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(label, callback_data=key)]
        for key, (_, label) in REGIONS.items()
    ])

def api_settings():
    base = os.getenv("API_BASE_URL", "").rstrip("/")
    secret = os.getenv("BOT_SECRET", "")
    if not base or not secret:
        raise RuntimeError("API_BASE_URL and BOT_SECRET must be configured")
    return base, secret

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Добро пожаловать в BlackGram!\n\nВыбери бесплатный регион номера:",
            reply_markup=region_keyboard(),
        )

async def choose_region(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    choice = REGIONS.get(query.data)
    if not choice or not query.from_user or not query.message:
        return
    if query.message.chat.type != "private":
        await query.edit_message_text("Для безопасности открой бота в личном чате и отправь /start.")
        return
    region, label = choice
    base, secret = api_settings()
    payload = {
        "tg_user_id": query.from_user.id,
        "chat_id": query.message.chat_id,
        "region": region,
        "display_name": (query.from_user.full_name or "BlackGram user")[:64],
    }
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.post(
            f"{base}/internal/bot/register",
            json=payload,
            headers={"X-Bot-Secret": secret},
        )
    if response.status_code == 200:
        data = response.json()
        await query.edit_message_text(
            f"Твой номер BlackGram: {data['number']}\nРегион: {label}\n\n"
            "Введи этот номер вручную в приложении BlackGram. "
            "Для входа запроси код — он придёт сюда, в этот бот. "
            "Номер предназначен только для BlackGram."
        )
    elif response.status_code == 409:
        await query.edit_message_text(
            "Этот Telegram-аккаунт уже связан с другим чатом. "
            "Один Telegram-аккаунт может иметь только один BlackGram-аккаунт."
        )
    else:
        logger.error("Registration API error: %s %s", response.status_code, response.text)
        await query.edit_message_text("Не удалось выдать номер. Попробуй позже командой /start.")

async def deliver_codes(context: ContextTypes.DEFAULT_TYPE) -> None:
    base, secret = api_settings()
    async with httpx.AsyncClient(timeout=15) as client:
        response = await client.get(f"{base}/internal/bot/outbox", headers={"X-Bot-Secret": secret})
        response.raise_for_status()
        for item in response.json():
            try:
                await context.bot.send_message(
                    chat_id=item["chat_id"],
                    text=f"🔐 Код входа в BlackGram: {item['code']}\nДействует 5 минут. Никому его не сообщай.",
                )
                await client.post(
                    f"{base}/internal/bot/outbox/{item['id']}/ack",
                    headers={"X-Bot-Secret": secret},
                )
            except Exception:
                logger.exception("Could not deliver code item %s", item.get("id"))

async def post_init(app: Application) -> None:
    app.job_queue.run_repeating(deliver_codes, interval=5, first=2)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "Выбери регион через /start. Бесплатно доступны +1, +222 и +52. "
            "+888 пока не подключён."
        )

def main() -> None:
    token = os.getenv("BOT_TOKEN")
    hostname = os.getenv("RENDER_EXTERNAL_HOSTNAME")
    webhook_secret = os.getenv("WEBHOOK_SECRET")
    webhook_path = os.getenv("WEBHOOK_PATH", "blackgram-webhook")
    port = int(os.getenv("PORT", "10000"))
    if not token:
        raise RuntimeError("BOT_TOKEN environment variable is missing")
    if not hostname or not webhook_secret:
        raise RuntimeError("Render webhook environment is not configured")
    webhook_secret = base64.urlsafe_b64encode(
        hashlib.sha256(webhook_secret.encode("utf-8")).digest()
    ).decode("ascii").rstrip("=")
    app = Application.builder().token(token).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(choose_region, pattern=r"^r(?:1|222|52)$"))
    logger.info("BlackGram Numbers webhook bot is starting")
    app.run_webhook(
        listen="0.0.0.0", port=port, url_path=webhook_path,
        webhook_url=f"https://{hostname}/{webhook_path}",
        secret_token=webhook_secret, allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=False,
    )

if __name__ == "__main__":
    main()
