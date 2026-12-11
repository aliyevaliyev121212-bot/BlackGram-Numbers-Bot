# BlackGram Numbers Bot

Telegram bot for issuing virtual numbers exclusively for BlackGram account registration.

## Current status
Starter bot only. No numbers or SMS codes are issued until a legitimate virtual-number provider is selected and its API is integrated. The bot must never display invented numbers or codes.

## Run
- Python 3.11+
- Set environment variable `BOT_TOKEN` to the token stored securely in the hosting platform.
- Install dependencies: `pip install -r requirements.txt`
- Start: `python bot.py`

## Planned integration
A provider that explicitly supports app-specific number allocation and inbound SMS via API is required. Provider credentials must be stored as hosting secrets, never committed to this repository.

## Privacy and abuse prevention
Only use numbers lawfully provisioned for this service. Add rate limits, expiry, user consent, and safeguards against account farming before launch.
