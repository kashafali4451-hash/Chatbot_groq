import os
from flask import Flask, render_template, request, jsonify
from groq import Groq
from dotenv import load_dotenv

load_dotenv(override=True)

app = Flask(__name__)

MODEL = "openai/gpt-oss-120b"
print("Using model:", MODEL)

SYSTEM_PROMPT = (
    "You are a helpful, friendly assistant. "
    "Reply in the same language the user writes in (English, Urdu, or Roman Urdu)."
)

VALID_ROLES = {"user", "assistant"}
MAX_HISTORY = 20


def generate_response(messages):
    """Groq se jawab leta hai. messages = [{'role': ..., 'content': ...}, ...]"""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages[-MAX_HISTORY:]
    completion = client.chat.completions.create(
        model=MODEL,
        messages=full_messages,
        temperature=0.7,
        max_tokens=1024,
    )
    return completion.choices[0].message.content


def validate_messages(messages):
    """Sahi ho to None, warna error message return karta hai."""
    if not isinstance(messages, list) or len(messages) == 0:
        return "messages khali hain"
    for m in messages:
        if not isinstance(m, dict):
            return "har message object hona chahiye"
        if m.get("role") not in VALID_ROLES:
            return "role sirf 'user' ya 'assistant' ho sakta hai"
        content = m.get("content")
        if not isinstance(content, str) or not content.strip():
            return "content khali nahi ho sakta"
    if messages[-1]["role"] != "user":
        return "aakhri message user ka hona chahiye"
    return None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages")

    error = validate_messages(messages)
    if error:
        return jsonify({"error": error}), 400

    try:
        reply = generate_response(messages)
    except Exception as e:
        return jsonify({"error": f"Groq error: {e}"}), 500

    return jsonify({"response": reply})


if __name__ == "__main__":
    app.run(debug=True)
