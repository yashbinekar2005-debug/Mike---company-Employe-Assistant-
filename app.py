import os
import logging
import asyncio
from dotenv import load_dotenv

load_dotenv()

from flask import Flask, request
from telegram import Update
from telegram.ext import (
    Application as PTBApplication,
    CommandHandler,
    MessageHandler,
    filters,
)

from handlers import (
    handle_leave_balance,
    handle_apply_leave,
    handle_salary_slip,
    handle_health_insurance_video,
    handle_rag_query,
)
from rag import classify_intent
from ingestion import build_index

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")
FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

ptb_app = None
bot = None

async def start(update: Update, context):
    name = update.effective_user.first_name
    await update.message.reply_text(
        f"Hello {name}! I'm the HR Assistant Bot for Next AI Technologies.\n\n"
        "I can help you with:\n"
        "- Leave balance inquiries\n"
        "- Leave applications\n"
        "- Salary slips\n"
        "- Health insurance claims\n"
        "- HR policy questions\n\n"
        "Try asking me:\n"
        "- 'What is my leave balance?'\n"
        "- 'I want to apply for leave'\n"
        "- 'Show my salary slip'\n"
        "- 'Health insurance claim process'\n"
        "- Any HR policy question"
    )

async def help_command(update: Update, context):
    await update.message.reply_text(
        "Available commands:\n"
        "/start - Welcome message\n"
        "/help - Show this help\n"
        "/balance - Check your leave balance\n\n"
        "Or just ask naturally!"
    )

async def handle_balance_command(update: Update, context):
    response = handle_leave_balance(update.effective_user.id)
    await update.message.reply_text(response)

async def handle_message(update: Update, context):
    user_id = update.effective_user.id
    message_text = update.message.text.strip()

    if not message_text:
        return

    logger.info(f"Message from user {user_id}: {message_text}")

    intent = classify_intent(message_text)
    logger.info(f"Classified intent: {intent}")

    try:
        if intent == "leave_balance":
            response = handle_leave_balance(user_id)
            await update.message.reply_text(response)

        elif intent == "apply_leave":
            response = handle_apply_leave(user_id, message_text)
            await update.message.reply_text(response)

        elif intent == "salary_slip":
            msg, file_path = handle_salary_slip(user_id)
            if file_path and os.path.exists(file_path):
                await update.message.reply_text(msg)
                with open(file_path, "rb") as f:
                    await update.message.reply_document(
                        document=f, filename=os.path.basename(file_path)
                    )
            else:
                await update.message.reply_text(msg)

        elif intent == "health_insurance_video":
            msg, file_path = handle_health_insurance_video(user_id)
            if file_path and os.path.exists(file_path):
                await update.message.reply_text(msg)
                with open(file_path, "rb") as f:
                    await update.message.reply_video(video=f)
            else:
                await update.message.reply_text(msg)

        else:
            response = handle_rag_query(message_text)
            await update.message.reply_text(response)

    except RuntimeError as e:
        if "LLM" in str(e) or "provider" in str(e):
            logger.error(f"LLM error: {e}")
            await update.message.reply_text(
                "I couldn't reach any AI model right now. Please make sure Ollama is running "
                "(or a cloud API key is configured in .env) and try again."
            )
        else:
            raise
    except Exception as e:
        logger.error(f"Error handling message: {e}", exc_info=True)
        await update.message.reply_text(
            "I encountered an error processing your request. Please try again later."
        )

async def post_init(application: PTBApplication):
    await application.bot.set_my_commands([
        ("start", "Start the bot"),
        ("help", "Show help"),
        ("balance", "Check leave balance"),
    ])

def init_ptb():
    global ptb_app, bot

    ptb_app = (
        PTBApplication.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    ptb_app.add_handler(CommandHandler("start", start))
    ptb_app.add_handler(CommandHandler("help", help_command))
    ptb_app.add_handler(CommandHandler("balance", handle_balance_command))
    ptb_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    bot = ptb_app.bot
    return ptb_app

@app.route("/webhook", methods=["POST"])
def webhook():
    if request.method == "POST":
        try:
            update = Update.de_json(request.get_json(force=True), bot)
            if ptb_app:
                asyncio.run_coroutine_threadsafe(
                    ptb_app.process_update(update),
                    ptb_app.loop
                )
        except Exception as e:
            logger.error(f"Webhook error: {e}", exc_info=True)
        return "OK", 200

@app.route("/health", methods=["GET"])
def health():
    return {"status": "healthy", "service": "rag-telegram-bot"}, 200

async def set_webhook():
    if not ptb_app:
        init_ptb()
    success = await ptb_app.bot.set_webhook(url=f"{WEBHOOK_URL}/webhook")
    if success:
        logger.info(f"Webhook set to {WEBHOOK_URL}/webhook")
    else:
        logger.error("Failed to set webhook")
    return success

def start_polling():
    global ptb_app
    if not ptb_app:
        init_ptb()
    logger.info("Starting bot in polling mode...")
    ptb_app.run_polling()

if __name__ == "__main__":
    import sys

    os.makedirs("data/pdfs", exist_ok=True)
    os.makedirs("data/media", exist_ok=True)
    os.makedirs("chroma_db", exist_ok=True)

    logger.info("Building RAG index...")
    try:
        build_index()
        logger.info("RAG index built successfully")
    except Exception as e:
        logger.warning(f"Could not build index: {e}. Make sure PDFs are in data/pdfs/")

    init_ptb()

    mode = sys.argv[1] if len(sys.argv) > 1 else "polling"

    if mode == "webhook":
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(set_webhook())
        logger.info(f"Starting Flask server on {FLASK_HOST}:{FLASK_PORT}")
        app.run(host=FLASK_HOST, port=FLASK_PORT)
    else:
        start_polling()
