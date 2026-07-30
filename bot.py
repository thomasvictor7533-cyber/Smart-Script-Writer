"""
Smart Script Writer — Telegram bot
Generates scripts for short-form video, long-form video, or AI image
prompts, tailored to whichever generator app the user is targeting.
"""
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

import config
from prompts import SCRIPT_TYPES
from ai_client import generate_script

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Conversation states
CHOOSING_TYPE, ASK_TOPIC, ASK_TONE, ASK_DURATION = range(4)


def type_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(v["label"], callback_data=k)]
        for k, v in SCRIPT_TYPES.items()
    ]
    return InlineKeyboardMarkup(buttons)


def result_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton("🔄 Regenerate", callback_data="regenerate")],
        [InlineKeyboardButton("✍️ New Script", callback_data="new_script")],
    ]
    return InlineKeyboardMarkup(buttons)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "👋 *Smart Script Writer*\n\n"
        "I write ready-to-use scripts and prompts for video and image "
        "generator apps (TikTok, YouTube, Midjourney, DALL-E, Sora, and more).\n\n"
        "What kind of script do you need?",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=type_keyboard(),
    )
    return CHOOSING_TYPE


async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    if query.data == "new_script":
        context.user_data.clear()
        await query.edit_message_text(
            "What kind of script do you need?", reply_markup=type_keyboard()
        )
        return CHOOSING_TYPE

    if query.data == "regenerate":
        return await do_generate(update, context, regenerate=True)

    script_type = query.data
    context.user_data["script_type"] = script_type
    label = SCRIPT_TYPES[script_type]["label"]
    await query.edit_message_text(f"Selected: {label}\n\nWhat's the topic or idea?")
    return ASK_TOPIC


async def ask_topic(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["topic"] = update.message.text
    await update.message.reply_text(
        "Got it. What tone or style? (e.g. funny, dramatic, professional, "
        "cinematic — or send /skip to use the default)"
    )
    return ASK_TONE


async def ask_tone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["tone"] = update.message.text
    return await ask_duration_prompt(update, context)


async def skip_tone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    return await ask_duration_prompt(update, context)


async def ask_duration_prompt(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    script_type = context.user_data["script_type"]
    label = SCRIPT_TYPES[script_type]["asks_duration_label"]
    await update.message.reply_text(f"{label} (or send /skip for default)")
    return ASK_DURATION


async def ask_duration(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["duration"] = update.message.text
    return await do_generate(update, context)


async def skip_duration(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    return await do_generate(update, context)


async def do_generate(update: Update, context: ContextTypes.DEFAULT_TYPE, regenerate=False) -> int:
    script_type = context.user_data.get("script_type")
    if not script_type:
        message = update.effective_message
        await message.reply_text("Let's start over. Use /start.")
        return ConversationHandler.END

    is_callback = update.callback_query is not None
    chat = update.effective_chat

    thinking = await chat.send_message("✨ Writing your script...")

    builder = SCRIPT_TYPES[script_type]["builder"]
    system_prompt = builder(context.user_data)
    user_message = (
        f"Topic: {context.user_data.get('topic')}\n"
        f"Tone: {context.user_data.get('tone', 'default')}\n"
        f"Duration/format: {context.user_data.get('duration', 'default')}"
    )

    try:
        script = await generate_script(system_prompt, user_message)
    except Exception as e:
        logger.exception("Generation failed")
        await thinking.edit_text(f"⚠️ Something went wrong generating your script:\n{e}")
        return ConversationHandler.END

    await thinking.delete()
    # Telegram messages cap at 4096 chars; split if needed
    for chunk in _chunk_text(script, 3800):
        await chat.send_message(chunk)

    await chat.send_message("What next?", reply_markup=result_keyboard())
    return CHOOSING_TYPE


def _chunk_text(text: str, size: int):
    for i in range(0, len(text), size):
        yield text[i : i + size]


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text("Cancelled. Send /start to begin again.")
    return ConversationHandler.END


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Send /start to generate a new script.\n"
        "During setup you can send /skip to use default tone/duration, "
        "or /cancel to stop."
    )


def main() -> None:
    config.validate_config()
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING_TYPE: [CallbackQueryHandler(choose_type)],
            ASK_TOPIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_topic)],
            ASK_TONE: [
                CommandHandler("skip", skip_tone),
                MessageHandler(filters.TEXT & ~filters.COMMAND, ask_tone),
            ],
            ASK_DURATION: [
                CommandHandler("skip", skip_duration),
                MessageHandler(filters.TEXT & ~filters.COMMAND, ask_duration),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("help", help_command))

    logger.info("Bot starting (provider=%s)...", config.AI_PROVIDER)
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
