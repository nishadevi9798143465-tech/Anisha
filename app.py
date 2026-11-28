from datetime import datetime
import asyncio
import edge_tts
from flask import Flask, jsonify, request, send_file

app = Flask(__name__)
VOICE = "hi-IN-SwaraNeural"
AUDIO_FILE = "/tmp/reply.mp3"


async def generate_tts(text: str, output_path: str):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_path)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_msg = str(data.get("message", "")).strip()

    if not user_msg:
        return jsonify({"reply": "Bolo Akash, main sun rahi hoon."})

    lower_msg = user_msg.lower()

    if any(w in lower_msg for w in ["namaste", "hello", "hi", "kaise ho", "kya haal"]):
        reply = "Namaste Akash! Main bilkul tayyar hoon. Batao aaj kya madad karoon?"
    elif "tum kaun" in lower_msg or "naam kya" in lower_msg:
        reply = "Main Anisha hoon, tumhari AI assistant."
    elif "time" in lower_msg or "samay" in lower_msg:
        now_str = datetime.utcnow().strftime("%H:%M UTC")
        reply = f"Server time abhi {now_str} hai."
    else:
        reply = f"Maine suna: {user_msg}. Tumhari baat samajh aa gayi Akash."

    return jsonify({"reply": reply})


@app.route("/api/tts", methods=["GET"])
def tts():
    text = request.args.get("text", "Namaste Akash").strip()
    if not text:
        text = "Namaste Akash"

    asyncio.run(generate_tts(text, AUDIO_FILE))
    return send_file(AUDIO_FILE, mimetype="audio/mpeg")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
