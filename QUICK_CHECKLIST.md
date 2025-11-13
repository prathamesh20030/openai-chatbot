# 🚀 Quick Start Checklist

## Before Running the App

- [ ] You have a Groq account (https://console.groq.com/)
- [ ] You have a valid **Groq API Key** (https://console.groq.com/keys)
- [ ] `.env` file exists in project root with:
  ```
  GROQ_API_KEY=gsk_... (no quotes!)
  FLASK_SECRET_KEY=your_secret_key
  PORT=7860
  ```

## Running the App

1. Open Command Prompt / PowerShell in the project folder
2. Activate virtual environment:
   ```cmd
   .venv\Scripts\activate
   ```
3. Start the app:
   ```cmd
   python app.py
   ```
4. Look for these success messages:
   ```
   Groq credentials: API key present=True, sample=gsk_...
   ✓ Groq API validation: access granted (models endpoint reachable)
   * Running on http://127.0.0.1:7860
   ```

## Testing the Chat

1. Open http://127.0.0.1:7860 in your browser
2. Register a new account
3. Send a message to the chatbot
4. You should get a response from Groq (or a clear error message explaining what's wrong)

## Troubleshooting

### Problem: "No Groq credentials configured"
- [ ] Check `.env` file exists in project root
- [ ] Check line reads: `GROQ_API_KEY=gsk_...` (no quotes)
- [ ] Restart the app

### Problem: "401/403 Unauthorized" error when chatting
- [ ] Go to https://console.groq.com/keys
- [ ] Verify your API key is active and correct
- [ ] If needed, create a new API key and update `.env`
- [ ] Restart the app

### Problem: Slow responses
- [ ] Groq API is usually very fast - check your internet connection
- [ ] Try your API key directly at https://console.groq.com/
- [ ] Restart the app

## Quick Links
- **Groq Console**: https://console.groq.com/
- **API Keys Management**: https://console.groq.com/keys
- **Groq Documentation**: https://console.groq.com/docs/
- **SETUP_GUIDE.md**: Detailed step-by-step instructions
- **README.md**: Project overview
- [ ] APIs & Services → Library → Search "Generative Language"
- [ ] Click **Generative Language API** and select **Enable**
- [ ] Go to Billing section → ensure billing is active
- [ ] Restart the app and try again

### Problem: "401" or "403" authentication error
- [ ] Check API key is correct (copy-paste from Google Cloud Console)
- [ ] Ensure API key has no restrictive HTTP referrer or IP filters
- [ ] Check Generative Language API is enabled (see 404 troubleshooting above)

## Quick Test Command

To verify your API key is loaded correctly without running the server:
```cmd
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('API Key loaded:', bool(os.environ.get('GEMINI_API_KEY')))"
```
Should print: `API Key loaded: True`

## Useful Files

- `README.md` — Overview and quick start
- `SETUP_GUIDE.md` — Step-by-step setup instructions
- `CHANGES_SUMMARY.md` — What was fixed and improved

---

**All set? Happy chatting! 🎉**
