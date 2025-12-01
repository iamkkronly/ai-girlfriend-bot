# AI Girlfriend Telegram Bot

This is a Telegram bot that acts as an AI girlfriend. It uses the HuggingFace Inference API for generating responses and supports deployment on various platforms like Railway, Render, Heroku, Koyeb, and VPS.

## Features
*   **Chat with AI**: Conversational responses using LLMs.
*   **Persona**: "Aarohi" - a loving and caring girlfriend.
*   **Premium Plans UI**: A mock-up of premium features (plans, payment info).
*   **Deployment Ready**: Configured for multiple cloud providers.
*   **Keep Alive**: Built-in HTTP server to prevent sleep on some free tiers.

## Prerequisites
1.  **Telegram Bot Token**: Get one from [BotFather](https://t.me/BotFather) on Telegram.
2.  **Gemini API Key** (Recommended): Get a free API key from [Google AI Studio](https://aistudio.google.com/app/apikey).
3.  **HuggingFace API Key** (Fallback): Get a free access token from [HuggingFace](https://huggingface.co/settings/tokens).

## Environment Variables
The bot requires the following environment variables:
*   `TELEGRAM_TOKEN`: Your Telegram Bot Token.
*   `GEMINI_API_KEY`: Your Google Gemini API Key. (Prioritized if present)
*   `HUGGINGFACE_API_KEY`: Your HuggingFace Access Token. (Fallback if Gemini key is missing)
*   `HUGGINGFACE_API_URL` (Optional): URL of the model you want to use. Defaults to `microsoft/DialoGPT-large`.
    *   *Recommended for chatting*: `https://api-inference.huggingface.co/models/microsoft/DialoGPT-large`
    *   *Recommended for instruction/persona*: `https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2` (requires adjusting the code payload slightly, see `main.py`).

## Deployment Instructions

### 1. Railway
1.  Fork this repository.
2.  Login to [Railway](https://railway.app/).
3.  Create a "New Project" > "Deploy from GitHub repo".
4.  Select this repo.
5.  Go to "Variables" and add `TELEGRAM_TOKEN`, `GEMINI_API_KEY`, and `HUGGINGFACE_API_KEY`.
6.  Railway will automatically detect the `Dockerfile` and deploy.

### 2. Render
1.  Fork this repository.
2.  Login to [Render](https://render.com/).
3.  Click "New +" > "Web Service".
4.  Connect your GitHub repository.
5.  Select "Python 3" as the environment (or Docker).
6.  **Build Command**: `pip install -r requirements.txt`
7.  **Start Command**: `python main.py`
8.  Go to "Advanced" and add Environment Variables (`TELEGRAM_TOKEN`, `GEMINI_API_KEY`, `HUGGINGFACE_API_KEY`).
9.  Render will deploy. The `utils.py` script keeps the bot alive on the port provided by Render.

### 3. Heroku
1.  Install Heroku CLI.
2.  Login: `heroku login`.
3.  Create an app: `heroku create your-app-name`.
4.  Set variables:
    ```bash
    heroku config:set TELEGRAM_TOKEN=your_token
    heroku config:set GEMINI_API_KEY=your_gemini_key
    heroku config:set HUGGINGFACE_API_KEY=your_hf_key
    ```
5.  Deploy:
    ```bash
    git push heroku main
    ```
6.  Scale the worker (though we use `web` in Procfile to bind port):
    ```bash
    heroku ps:scale web=1
    ```

### 4. Koyeb
1.  Login to [Koyeb](https://koyeb.com/).
2.  Create a new App.
3.  Select GitHub as the source and choose this repository.
4.  In "Environment variables", add `TELEGRAM_TOKEN`, `GEMINI_API_KEY`, and `HUGGINGFACE_API_KEY`.
5.  Koyeb will detect the `Dockerfile` or `requirements.txt` and deploy.

### 5. VPS (Virtual Private Server)
1.  SSH into your VPS.
2.  Clone the repository:
    ```bash
    git clone https://github.com/your-username/ai-girlfriend-bot.git
    cd ai-girlfriend-bot
    ```
3.  Install dependencies:
    ```bash
    pip3 install -r requirements.txt
    ```
4.  Create a `.env` file:
    ```
    TELEGRAM_TOKEN=your_token
    GEMINI_API_KEY=your_gemini_key
    HUGGINGFACE_API_KEY=your_hf_key
    ```
5.  Run the bot:
    ```bash
    python3 main.py
    ```
    *Use `nohup python3 main.py &` to run in background.*

## Customization
*   **Persona**: Edit `main.py` to change the system prompt or welcome message.
*   **Model**: Change the `HUGGINGFACE_API_URL` to use different models.
