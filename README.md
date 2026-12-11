# BlackGram Numbers Bot

Telegram bot for issuing virtual numbers exclusively for BlackGram account registration.

## Current status
Starter bot only. No numbers or SMS codes are issued until a legitimate virtual-number provider is selected and its API is integrated. The bot must never display invented numbers or codes.

## Free Render deployment
This repository includes a Render Blueprint for a free web service using Telegram webhooks.

1. Sign in to Render and choose **New → Blueprint**.
2. Connect this GitHub repository and deploy the Blueprint.
3. In the service environment settings, add `BOT_TOKEN` with the token from BotFather. Never commit the token or send it in chat.
4. Wait for the service to become Live, then send `/start` to the bot.

The Blueprint generates `WEBHOOK_SECRET`; `WEBHOOK_PATH` is configured automatically. Render's free web service can sleep when idle, so the first reply after inactivity may be delayed while it wakes. This is a free tier, not a guaranteed uninterrupted 24/7 server.

## Local development
The production entry point uses a webhook and requires the Render environment variables. For local polling development, use a separate local-only runner rather than putting a bot token in source control.

## Planned integration
A provider that explicitly supports app-specific number allocation and inbound SMS via API is required. Provider credentials must be stored as hosting secrets, never committed to this repository.

## Privacy and abuse prevention
Only use numbers lawfully provisioned for this service. Add rate limits, expiry, user consent, and safeguards against account farming before launch.
