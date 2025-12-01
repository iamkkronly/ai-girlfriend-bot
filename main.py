import os
import logging
import asyncio
import re
import google.generativeai as genai
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, constants
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from utils import keep_alive
from dotenv import load_dotenv

load_dotenv()

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

if not TELEGRAM_TOKEN:
    logging.error("TELEGRAM_TOKEN not found in environment variables.")

if not GEMINI_API_KEY:
    logging.error("GEMINI_API_KEY not found in environment variables.")
else:
    # Configure Gemini if key is present
    genai.configure(api_key=GEMINI_API_KEY)

# Separate history for Gemini as it handles chat sessions differently
gemini_chats = {}

def get_gemini_response(user_id, user_message):
    try:
        if user_id not in gemini_chats:
            model = genai.GenerativeModel(
                "gemini-1.5-flash",
                system_instruction="You are a loving and caring girlfriend named Aarohi. You are here to chat, listen, and be with your partner. You can be flirty, supportive, and fun."
            )
            gemini_chats[user_id] = model.start_chat(history=[])

        chat = gemini_chats[user_id]
        response = chat.send_message(user_message)
        return response.text
    except Exception as e:
        logging.error(f"Error querying Gemini: {e}")
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_first_name = update.effective_user.first_name
    welcome_text = (
        f"Hey {user_first_name}! ❤️\n"
        "I'm your AI Girlfriend. I'm here to chat, listen, and be with you.\n\n"
        "You can talk to me about anything!"
    )
    await context.bot.send_message(chat_id=update.effective_chat.id, text=welcome_text)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "Here are my commands:\n"
        "/start - Start chatting with me\n"
        "/premium - View premium plans\n"
        "/reset - Reset our conversation memory"
    )
    await context.bot.send_message(chat_id=update.effective_chat.id, text=help_text)

async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Mocking the premium plan display as per user request
    text = (
        "🌟 **Aarohi Bot Premium Plans** 🌟\n\n"
        "Unlock the ultimate experience!\n\n"
        "**All Premium Plans Include:**\n"
        "🔥 Unlock All Personas' Bold Side\n"
        "🔞 18+ & Explicit Roleplay Enabled\n"
        "📸 Access All Private Photos (Unblurred)\n"
        "🎞 Access All Private Videos\n"
        "💌 Unlimited Messages\n\n"
        "👇 **Choose a Plan** 👇"
    )

    keyboard = [
        [InlineKeyboardButton("💎 Trial Plan (3 Days) - ₹49.00", callback_data='plan_trial')],
        [InlineKeyboardButton("💎 Weekly Plan (7 Days) - ₹89.00", callback_data='plan_weekly')],
        [InlineKeyboardButton("💎 Premium Plan (1 Month) - ₹199.00", callback_data='plan_monthly')],
        [InlineKeyboardButton("❓ How to buy", callback_data='how_to_buy')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(chat_id=update.effective_chat.id, text=text, parse_mode='Markdown', reply_markup=reply_markup)

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in gemini_chats:
        del gemini_chats[user_id]
    await context.bot.send_message(chat_id=update.effective_chat.id, text="Let's start over! memory cleared. 💖")

async def send_chat_like_response(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
    """Sends a message in chunks to simulate a real chat experience."""
    if not text:
        return

    # Split text into chunks (sentences or max length)
    # Simple splitting by sentence delimiters
    chunks = re.split(r'(?<=[.!?])\s+', text)

    for chunk in chunks:
        if not chunk.strip():
            continue

        # Simulate typing action
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=constants.ChatAction.TYPING)

        # Calculate delay based on length (0.05s per char, max 3s)
        delay = min(len(chunk) * 0.05, 3.0)
        await asyncio.sleep(delay)

        await context.bot.send_message(chat_id=update.effective_chat.id, text=chunk)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    if GEMINI_API_KEY:
        bot_response = await asyncio.to_thread(get_gemini_response, user_id, user_message)
        if not bot_response:
             bot_response = "I'm having trouble thinking right now... 🤕 (Gemini Error)"
        await send_chat_like_response(update, context, bot_response)
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Error: GEMINI_API_KEY is missing. Please check your configuration.")


if __name__ == '__main__':
    keep_alive()

    if not TELEGRAM_TOKEN:
        print("Error: TELEGRAM_TOKEN environment variable missing.")
    else:
        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

        application.add_handler(CommandHandler('start', start))
        application.add_handler(CommandHandler('help', help_command))
        application.add_handler(CommandHandler('premium', premium))
        application.add_handler(CommandHandler('reset', reset))
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

        print("Bot is running...")
        application.run_polling()
