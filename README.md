# Fullstack Chatbot (single app)

This is a combined frontend+backend Flask application that provides a chat assistant. It supports register/login, persistent chat history, and "New chat" sessions. The app uses Groq API for intelligent responses.

Features
- Single combined app (no separate frontend/backend repos)
- Register / Login using SQLite
- Chat sessions (new chat) and history per user
- Groq API integration for natural language responses
- Responsive web UI

Quick start

1. **Get a Groq API key:**
   - Go to https://console.groq.com/keys and create an API key
   - Copy your API key for use in the `.env` file

2. **Set up the project:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Create `.env` file** in the project root with:
   ```
   GROQ_API_KEY=your_api_key_here
   FLASK_SECRET_KEY=your_secret_key_here
   PORT=7860
   ```
   ⚠️ Do NOT wrap your API key in quotes.

4. **Run the app:**
   ```powershell
   set FLASK_APP=app.py
   set FLASK_ENV=development
   flask run --port=7860
   ```

5. Open http://127.0.0.1:7860 in your browser, register, and start chatting!

Troubleshooting
- **"No Groq credentials configured"**: Check `.env` exists and has `GROQ_API_KEY=...` (no quotes).
- **"401/403 Unauthorized"**: Verify your Groq API key is correct and active at https://console.groq.com/keys.
- See `SETUP_GUIDE.md` for detailed setup and troubleshooting.

Tech Stack
- **Backend**: Flask, SQLAlchemy, Flask-Bcrypt
- **Frontend**: HTML, CSS, JavaScript
- **AI**: Google Gemini Generative Language API
- **Database**: SQLite

Notes
- Chat messages are stored in SQLite `data.db`.
- For production, use a proper WSGI server (Gunicorn), HTTPS, and secure secret keys.
- API keys should be stored securely (environment variables, cloud secret managers, not in `.env` files for production).
