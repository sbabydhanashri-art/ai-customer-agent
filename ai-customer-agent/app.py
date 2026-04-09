from flask import Flask, render_template, request, jsonify
import json
import random

# Try importing OpenAI (optional)
try:
    from openai import OpenAI
    USE_AI = True
except:
    USE_AI = False

app = Flask(__name__)

# 👉 If you later get correct OpenAI key, put it here
API_KEY = "AIzaSyCcIpPxDloKLUxBR1pnZYAeR5ZgJHrQ2Bk"

if USE_AI:
    try:
        client = OpenAI(api_key=API_KEY)
    except:
        USE_AI = False


# ---------------- MEMORY ---------------- #

def load_memory():
    try:
        with open("memory.json", "r") as f:
            return json.load(f)
    except:
        return {"history": []}

def save_memory(data):
    with open("memory.json", "w") as f:
        json.dump(data, f)


# ---------------- FALLBACK AI ---------------- #

def fallback_response(user_input, channel):
    text = user_input.lower()

    if "refund" in text:
        responses = [
            "I understand your refund request. Please share your order ID.",
            "Refund process started. Can you provide order details?",
            "I'll help you with your refund. Please confirm your order number."
        ]

    elif "delay" in text or "late" in text:
        responses = [
            "Sorry for the delay. Let me check your order status.",
            "Your order seems delayed. We are working on it.",
            "Apologies for the delay. We’ll update you soon."
        ]

    elif "angry" in text or "worst" in text:
        responses = [
            "I understand your frustration. Escalating to human agent.",
            "Sorry for the inconvenience. Connecting you to support.",
            "We apologize. A human agent will assist you shortly."
        ]

    elif "hello" in text or "hi" in text:
        responses = [
            "Hello! How can I help you today?",
            "Hi there! What can I do for you?",
            "Hey! How can I assist?"
        ]

    else:
        responses = [
            f"Thanks for contacting via {channel}. Please share more details.",
            "I'm here to help. Can you explain more?",
            "Let me assist you better with more information."
        ]

    return random.choice(responses)


# ---------------- AI RESPONSE ---------------- #

def generate_ai_response(user_input, history, channel):
    if not USE_AI:
        return fallback_response(user_input, channel)

    try:
        messages = [{"role": "system", "content": "You are a helpful customer support AI."}]

        for h in history[-5:]:
            messages.append({"role": "user", "content": h["user"]})

        messages.append({"role": "user", "content": user_input})

        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        return completion.choices[0].message.content

    except:
        return fallback_response(user_input, channel)


# ---------------- ROUTES ---------------- #

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()

    user_input = data.get("message")
    channel = data.get("channel")

    memory = load_memory()
    history = memory["history"]

    history.append({"user": user_input, "channel": channel})

    # Generate response
    response = generate_ai_response(user_input, history, channel)

    # Memory awareness
    if len(history) > 1:
        response += " (I remember your previous conversation.)"

    # Escalation logic
    escalate = any(word in user_input.lower() for word in ["angry", "worst", "complaint"])

    if escalate:
        response += "\n\n⚠ Escalating to human agent."

    memory["history"] = history
    save_memory(memory)

    return jsonify({
        "response": response,
        "escalate": escalate
    })


# ---------------- MAIN ---------------- #

if __name__ == "__main__":
    print("🚀 AI Customer Agent Running (Hybrid Mode)...")
    app.run(debug=True)