# Smart Script Writer — Telegram Bot

Generates ready-to-use scripts and prompts for video/image generator apps:
- 🎬 Short-form video (TikTok, Reels, Shorts)
- 🖼️ AI image prompts (Midjourney, DALL-E, Stable Diffusion, Flux, etc.)
- 📹 Long-form video scripts (YouTube, ads, explainers)

The user picks the type inline, then the bot asks for topic, tone, and
length/aspect ratio, and generates the script via Anthropic or OpenAI.

## Setup

1. **Get a Telegram bot token**
   - Message [@BotFather](https://t.me/BotFather) on Telegram
   - Send `/newbot` and follow the prompts
   - Copy the token it gives you

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and fill in:
   - `TELEGRAM_BOT_TOKEN` — from BotFather
   - `AI_PROVIDER` — `anthropic` or `openai`
   - `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` — whichever provider you chose

4. **Run the bot**
   ```bash
   python bot.py
   ```

5. Open your bot in Telegram and send `/start`.

## Files

| File | Purpose |
|---|---|
| `bot.py` | Main bot: conversation flow, Telegram handlers |
| `prompts.py` | System prompt templates per script type |
| `ai_client.py` | Wrapper that calls Anthropic or OpenAI |
| `config.py` | Loads settings from `.env` |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for your secrets |

## Extending it

- **Add a new script type**: add an entry to `SCRIPT_TYPES` in `prompts.py`
  with a `label`, a prompt-builder function, and a duration-question label.
- **Add per-user history/favorites**: swap `context.user_data` for a small
  SQLite store keyed by `update.effective_user.id`.
- **Deploy 24/7**: run on a small VPS, Railway, or Render with
  `python bot.py` as a background worker (polling mode needs no public URL).

## Notes

- Uses **polling** (not webhooks) — simplest to run anywhere, no server/HTTPS needed.
- Telegram messages are capped at 4096 characters; long scripts are
  automatically split into multiple messages.
- Swap `AI_PROVIDER` in `.env` any time — no code changes needed.
