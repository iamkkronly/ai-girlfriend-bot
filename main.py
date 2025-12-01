import os
import logging
import requests
import json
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
HUGGINGFACE_API_KEY = os.getenv('HUGGINGFACE_API_KEY')
HUGGINGFACE_API_URL = os.getenv('HUGGINGFACE_API_URL', "https://api-inference.huggingface.co/models/microsoft/DialoGPT-large")
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

if not TELEGRAM_TOKEN:
    logging.error("TELEGRAM_TOKEN not found in environment variables.")

# Configure Gemini if key is present
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Global dictionary to store user history for context (simple in-memory storage)
user_histories = {}
# Separate history for Gemini as it handles chat sessions differently
gemini_chats = {}

async def query_huggingface(payload):
    headers = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}
    try:
        response = requests.post(HUGGINGFACE_API_URL, headers=headers, json=payload)
        return response.json()
    except Exception as e:
        logging.error(f"Error querying HuggingFace: {e}")
        return None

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
    if user_id in user_histories:
        del user_histories[user_id]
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

    # Priority: Gemini > HuggingFace
    if GEMINI_API_KEY:
        bot_response = await asyncio.to_thread(get_gemini_response, user_id, user_message)
        if not bot_response:
             bot_response = "I'm having trouble thinking right now... 🤕 (Gemini Error)"
        await send_chat_like_response(update, context, bot_response)
        return

    # Fallback to HuggingFace implementation

    # Init history
    if user_id not in user_histories:
        user_histories[user_id] = []

    # Append user message
    user_histories[user_id].append(user_message)

    # Prepare payload for DialoGPT or similar conversational models
    # Note: Different models require different inputs.
    # For a simple "Girlfriend" persona using a generic model, we might need to prepend a system prompt
    # if the model supports it, or just rely on the conversation flow.
    # DialoGPT takes 'inputs' as a single string or list.

    # Let's try to frame it simply.

    # Construct prompt
    payload = {
        "inputs": {
            "text": user_message,
            "past_user_inputs": user_histories[user_id][:-1],
            "generated_responses": [] # We would store bot responses here if we were tracking them strictly aligned
        }
    }

    # For models like Mistral or others on HF Inference API, the format might be just "inputs": "string"
    # I will stick to a simple prompt-response for generic compatibility or adjust for DialoGPT.

    # Decide payload format based on model
    if "DialoGPT" in HUGGINGFACE_API_URL:
        # DialoGPT uses past inputs for context
        api_payload = payload
    else:
        # Generic text generation or Instruct models often take a single prompt string
        # We manually construct history for them if needed, but for simplicity/robustness with API limits:
        # We will try to include a few recent messages in the prompt if it's an instruct model
        # or just send the current message + persona.

        # Simple memory handling: last 3 exchanges
        history_text = ""
        recent_history = user_histories[user_id][-6:-1] # Last few messages (mixed user/bot ideally, but we only have user here currently)
        # Since we don't strictly store bot responses in the same list in this simple version,
        # we will just use the current message with the persona prompt.

        prompt = f"You are a loving and caring girlfriend named Aarohi. User: {user_message}\nAarohi:"
        api_payload = {"inputs": prompt}

    response_data = await query_huggingface(api_payload)

    bot_response = "I'm having trouble thinking right now... 🤕"

    if response_data and isinstance(response_data, list) and len(response_data) > 0:
        if 'generated_text' in response_data[0]:
            bot_response = response_data[0]['generated_text']
            # Clean up if the model echoes the prompt
            if bot_response.startswith(prompt):
                bot_response = bot_response[len(prompt):].strip()
        elif 'generated_responses' in response_data: # DialoGPT specific
             bot_response = response_data['generated_responses'][-1]
    elif response_data and isinstance(response_data, dict) and 'error' in response_data:
        bot_response = f"Error: {response_data['error']}"

    # Append bot response to history for DialoGPT context
    if "DialoGPT" in HUGGINGFACE_API_URL:
        # For DialoGPT payload structure, we rely on the client side list usually,
        # but here we just store it in our memory list if we want to improve logic later.
        pass

    await send_chat_like_response(update, context, bot_response)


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
