# Step-by-Step Setup Guide (Beginner-Friendly)

## 📋 What You Need Before Starting

You need 2 things before running this app:
1. **Groq API Key** (for the model to answer questions)
2. **Flask Secret Key** (to secure user sessions)

---

## 🔑 Step 1: Get Your Groq API Key

### Where to get it:
1. Go to **https://console.groq.com/keys**
2. Sign in or create a Groq account
3. Click **"Create New API Key"**
4. Copy the API key. Keep it secret.

### Important Notes:
- Groq API is free to use with generous rate limits
- No billing setup required
- Your API key is immediately active once created

---

## 🔐 Step 2: Generate Flask Secret Key

This is used to encrypt user session cookies (login info).

### On Windows (PowerShell or CMD):

Open **Command Prompt** (cmd) or **PowerShell** and run:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the printed string; that's your secret key.

---

## 📝 Step 3: Create .env File

In your project folder (`Fullstack-Chatbot`), create a file named `.env` (note: no extension, just `.env`).

### Content of `.env` file:

```
FLASK_SECRET_KEY=your-generated-secret-key-here
GROQ_API_KEY=your-groq-api-key-here
PORT=7860
```

**⚠️ Important:** 
- Don't share your `.env` file! Keep `GROQ_API_KEY` and `FLASK_SECRET_KEY` secret.
- **Do NOT wrap your API key in quotes**. It should look like: `GROQ_API_KEY=gsk_...` (no quotes).

---

## 📦 Step 4: Install Dependencies

1. Open **Command Prompt** in your project folder
2. Create a virtual environment:

```cmd
python -m venv .venv
```

3. Activate the virtual environment:

```cmd
 .venv\\Scripts\\activate
```

4. Install required packages:

```cmd
pip install -r requirements.txt
```

---

## 🚀 Step 5: Run the App

With the virtual environment still activated:

```cmd
set FLASK_APP=app.py
set FLASK_ENV=development
flask run --port=7860
```

You should see:

```
Groq credentials: API key present=True, sample=gsk_...
✓ Groq API validation: access granted (models endpoint reachable)
 * Running on http://127.0.0.1:7860
```

Open your browser to **http://127.0.0.1:7860** and enjoy!

---

## 🆘 Troubleshooting

### "No Groq credentials configured"
- Ensure `.env` file is in the project root folder
- Check the line: `GROQ_API_KEY=gsk_...` (no quotes, no spaces)
- Restart the app

### "401/403 Unauthorized" when chatting
- Go to https://console.groq.com/keys
- Verify your API key is correct
- Try regenerating the key if needed
- Restart the app with the new key

### Slow responses or timeouts
- Groq API is very fast, but network issues can occur
- Check your internet connection
- Try again in a few seconds

---

## 📞 Need More Help?

- **Groq Documentation**: https://console.groq.com/docs/
- **Flask Documentation**: https://flask.palletsprojects.com/
- Check `README.md` for a quick overview

```
 * Running on http://127.0.0.1:7860
```

---

## 🌐 Step 6: Use the App

1. Open your browser and go to **http://127.0.0.1:7860**
2. Register and login
3. Start chatting — responses come from the Groq API.

---

## 🎉 You're Done!

Your chatbot is now set up. Start chatting and enjoy! 🚀
