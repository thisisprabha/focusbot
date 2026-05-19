# FocusBot

Discord bot that actually helps you build instead of just talking about building.

## What It Does

- `/focus [minutes]` — DND mode. Suppresses @ pings, logs them for later.
- `/status` — Shows your last 24h GitHub activity (commits, PRs).
- `/summary` — Daily digest of what you actually shipped.
- `/linkgithub <username>` — Connect your GitHub so the bot can track your work.

## GitHub Integration

1. Set up a webhook on your repo: `Settings → Webhooks → Add webhook`
2. Payload URL: `https://your-server.com/webhook/github`
3. Content type: `application/json`
4. Secret: match `GITHUB_WEBHOOK_SECRET` in your `.env`
5. Events: **Push**, **Pull requests**

The bot auto-logs your commits and PRs so `/status` and `/summary` actually show real work.

## Setup

```bash
# 1. Clone
git clone https://github.com/thisisprabha/focusbot.git
cd focusbot

# 2. Create venv & install
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Edit .env with your Discord token, guild ID, webhook secret

# 4. Start
python bot.py          # Discord bot
python github_webhook.py  # Webhook receiver (separate terminal)
```

## Deploy

Bot needs two processes running:
- `bot.py` — Discord client (needs internet, persistent)
- `github_webhook.py` — HTTP receiver (needs public endpoint or tunnel)

For free hosting: Railway/Render for bot, Ngrok for local webhook testing.

## Commands

| Command | Description |
|---------|-------------|
| `/focus [25]` | Enter focus mode (default 25 min) |
| `/unfocus` | End focus mode |
| `/status` | 24h GitHub activity overview |
| `/summary` | Detailed daily summary as text + file |
| `/linkgithub <user>` | Link GitHub username |
