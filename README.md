# BlackGram Numbers Bot

> **Статус: устаревший прототип.** Не разворачивайте этот отдельный webhook-бот вместе с текущим BlackGram API: маршрут `/internal/bot/register`, который ожидает этот бот, в актуальном Ktor-сервере не используется. Текущий BLACKGRAM AUTH BOT уже встроен в Ktor backend. Для него задайте `AUTH_BOT_TOKEN` и `AUTH_BOT_USERNAME` в переменных окружения сервера; команды: `/number`, `/code`, `/status`. Исходники этого репозитория сохранены для истории и возможной последующей интеграции.

Telegram bot for issuing app-specific BlackGram identifiers and delivering BlackGram login codes.

## Available free regions
- `+1`
- `+222`
- `+52`

`+888` is intentionally disabled and reserved for a possible future paid option. These identifiers are only for BlackGram; they are not ordinary telephone lines, SIMs, or numbers for other services.

## Free Render deployment
This repository includes a Render Blueprint for a free web service using Telegram webhooks.

1. Choose **New → Blueprint** and connect this repository.
2. Set `BOT_TOKEN` from BotFather.
3. Set `API_BASE_URL` to the public base URL of the deployed BlackGram API (without a trailing slash).
4. Set `BOT_SECRET` to exactly the same secret configured on the BlackGram API.
5. Deploy and wait until the service is Live.

Render generates `WEBHOOK_SECRET`; `WEBHOOK_PATH` is configured automatically. Free web services may sleep when idle, so the first response after inactivity can be delayed. This is not guaranteed 24/7 hosting.

## How it works
The bot asks the user to select a free region, then requests a number from the BlackGram API. The API binds the account to the Telegram user ID and chat ID and returns the same account if that Telegram identity starts again. Login codes are generated and validated by the API, expire after five minutes, and are delivered through the bot outbox.

The BlackGram app user manually enters the issued number. The API generates login codes and sends them directly to the bound Telegram chat through the bot token stored only in the API host's environment. The API rejects unknown numbers and invalid, expired, or already-used codes. Public self-registration is disabled.

## Secrets
Never commit `BOT_TOKEN`, `BOT_SECRET`, or other credentials to the repository or send them in chat. Store them only in hosting environment settings.
