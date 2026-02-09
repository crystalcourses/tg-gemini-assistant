# Telegram Gemini Bot

Simple Telegram bot that replies with Gemini and keeps chat history (context).

## Setup
1) Create .env (use .env.example):
- BOT_TOKEN=...
- GEMINI_API_KEY=...

2) Install deps:
```powershell
python -m venv .venv
pip install -r requirements.txt
```

## Run
```powershell
python src/bot.py
```

## Commands 
/start reset context
/help help

Button: New request resets context too.
::contentReference[oaicite:0]{index=0}
