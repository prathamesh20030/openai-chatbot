import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
from pathlib import Path
import requests
import json

# Load .env from the project directory (not the current working directory)
basedir = Path(__file__).resolve().parent
load_dotenv(dotenv_path=basedir / '.env')


def _redact(val: str) -> str:
    """Redact sensitive values for logging (show only first/last few chars)."""
    if not val:
        return "(none)"
    s = str(val)
    if len(s) <= 10:
        return s[0:4] + "..." + s[-4:]
    return s[0:6] + "..." + s[-4:]


GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

if not GROQ_API_KEY:
    print("Warning: No Groq API key found. Set GROQ_API_KEY in .env")
else:
    print("Groq credentials: API key present=" + str(bool(GROQ_API_KEY)) + ", sample=" + _redact(GROQ_API_KEY))


def _validate_groq_api_on_startup():
    """
    Test that the Groq API is accessible by making a simple API call.
    """
    if not GROQ_API_KEY:
        return  # Skip if no API key configured
    try:
        test_url = "https://api.groq.com/openai/v1/models"
        headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
        r = requests.get(test_url, headers=headers, timeout=5)
        if r.status_code == 200:
            print("✓ Groq API validation: access granted (models endpoint reachable)")
        elif r.status_code == 401 or r.status_code == 403:
            print("✗ Groq API validation failed: authentication error (401/403). Check API key.")
        else:
            print(f"⚠ Groq API validation: unexpected HTTP {r.status_code}")
    except Exception as e:
        print(f"⚠ Groq API validation skipped (network error or timeout): {str(e)[:100]}")


# Validate API access at startup (optional, can be disabled for faster startup)
_validate_groq_api_on_startup()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///data.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret")

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)


class ChatSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    title = db.Column(db.String(200), default="New chat")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("chat_session.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    role = db.Column(db.String(16))  # 'user' or 'assistant'
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)




def get_ai_response(session_id, user_id):
    """Get response from Groq API based on user message.

    This uses the Groq API which is compatible with OpenAI's chat completion format.
    """
    # Get previous messages for context
    try:
        print("get_ai_response called: GROQ_API_KEY present=" + str(bool(GROQ_API_KEY)) + ", sample=" + _redact(GROQ_API_KEY))
    except Exception as _:
        # don't fail on logging
        print("get_ai_response: credential debug print failed")

    history = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).all()

    # Build messages in OpenAI format for Groq API
    messages = []
    for msg in history:
        if msg.content:  # Ensure content is not None or empty
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

    if not messages:
        return "Sorry, I can't respond to an empty message."

    if not GROQ_API_KEY:
        print("get_ai_response: No Groq API key configured.")
        return "No Groq API key configured."

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 500
    }

    # for debugging, print the payload
    print("Groq payload:", json.dumps(payload, indent=2))

    url = "https://api.groq.com/openai/v1/chat/completions"

    try:
        r = requests.post(url, json=payload, headers=headers, timeout=30)
        r.raise_for_status()
        data = r.json()
        
        # Extract response from OpenAI format
        if "choices" in data and len(data["choices"]) > 0:
            answer = data["choices"][0].get("message", {}).get("content", "(no answer received from Groq)")
        else:
            answer = "(no answer received from Groq)"
    except Exception as e:
        # Provide more actionable errors for common HTTP problems
        try:
            if isinstance(e, requests.exceptions.HTTPError) and e.response is not None:
                status = e.response.status_code
                print(f"Groq API error (HTTP): {status} - {e}")
                if status == 401 or status == 403:
                    answer = (
                        "Groq API returned an authentication error (401/403). "
                        "Check that your API key is correct."
                    )
                else:
                    answer = f"Groq API HTTP error {status}: {str(e)[:200]}"
            else:
                print(f"Groq API error: {e}")
                answer = f"Sorry, I encountered an error calling Groq: {str(e)[:200]}"
        except Exception as ex:
            print(f"Groq API error (non-HTTP): {ex}")
            answer = f"Sorry, I encountered an error calling Groq: {str(e)[:200]}"

    return answer



@app.before_request
def setup():
    db.create_all()


def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    return User.query.get(uid)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        if not username or not password:
            return render_template("register.html", error="Missing fields")
        if User.query.filter_by(username=username).first():
            return render_template("register.html", error="Username taken")
        pw_hash = bcrypt.generate_password_hash(password).decode()
        user = User(username=username, password_hash=pw_hash)
        db.session.add(user)
        db.session.commit()
        session["user_id"] = user.id
        return redirect(url_for("chat_ui"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if not user or not bcrypt.check_password_hash(user.password_hash, password):
            return render_template("login.html", error="Invalid credentials")
        session["user_id"] = user.id
        return redirect(url_for("chat_ui"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    if not current_user():
        return redirect(url_for("login"))
    return redirect(url_for("chat_ui"))


@app.route('/debug/creds')
def debug_creds():
    # Redacted credential status endpoint for local debugging only
    api = bool(os.environ.get('GROQ_API_KEY'))
    return jsonify({
        'groq_api_key_present': api
    })


@app.route("/chat")
def chat_ui():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    # load sessions
    sessions = ChatSession.query.filter_by(user_id=user.id).order_by(ChatSession.created_at.desc()).all()
    return render_template("chat.html", sessions=sessions, user=user)


@app.route("/api/sessions")
def api_sessions():
    user = current_user()
    if not user:
        return jsonify({"error": "not authenticated"}), 401
    sessions = ChatSession.query.filter_by(user_id=user.id).order_by(ChatSession.created_at.desc()).all()
    out = []
    for s in sessions:
        last = ChatMessage.query.filter_by(session_id=s.id).order_by(ChatMessage.created_at.desc()).first()
        out.append({"id": s.id, "title": s.title, "created_at": s.created_at.isoformat(), "last": last.content if last else None})
    return jsonify(out)


@app.route("/api/new_chat", methods=["POST"])
def api_new_chat():
    user = current_user()
    if not user:
        return jsonify({"error": "not authenticated"}), 401
    title = request.json.get("title") or "New chat"
    cs = ChatSession(user_id=user.id, title=title)
    db.session.add(cs)
    db.session.commit()
    return jsonify({"id": cs.id, "title": cs.title})


@app.route("/api/message", methods=["POST"])
def api_message():
    user = current_user()
    if not user:
        return jsonify({"error": "not authenticated"}), 401
    payload = request.json
    text = payload.get("text")
    if not text or not text.strip():
        return jsonify({"error": "Empty message"}), 400
    session_id = payload.get("session_id")
    new_chat = payload.get("new_chat")
    if new_chat or not session_id:
        cs = ChatSession(user_id=user.id, title=text[:100] if text else "New chat")
        db.session.add(cs)
        db.session.commit()
        session_id = cs.id
    else:
        cs = ChatSession.query.get(session_id)
        if not cs or cs.user_id != user.id:
            return jsonify({"error": "invalid session"}), 400

    # store user message
    um = ChatMessage(session_id=session_id, user_id=user.id, role="user", content=text)
    db.session.add(um)
    db.session.commit()

    # Get AI response
    answer = get_ai_response(session_id, user.id)

    am = ChatMessage(session_id=session_id, user_id=user.id, role="assistant", content=answer)
    db.session.add(am)
    db.session.commit()

    return jsonify({"response": answer, "session_id": session_id})


@app.route("/api/history/<int:session_id>")
def api_history(session_id):
    user = current_user()
    if not user:
        return jsonify({"error": "not authenticated"}), 401
    cs = ChatSession.query.get(session_id)
    if not cs or cs.user_id != user.id:
        return jsonify({"error": "invalid session"}), 400
    msgs = ChatMessage.query.filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).all()
    out = [{"role": m.role, "content": m.content, "created_at": m.created_at.isoformat()} for m in msgs]
    return jsonify(out)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 7860)))
