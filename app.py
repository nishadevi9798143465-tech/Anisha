import os
import re
import tempfile
import asyncio
from flask import Flask, request, jsonify, Response
import edge_tts

app = Flask(__name__)
PRIMARY_VOICE = "hi-IN-SwaraNeural"

def _clean_for_tts(text: str) -> str:
    t = re.sub(r'https?://\S+|www\.\S+', '', text or '')
    t = re.sub(r'[_/\\*#`~|<>()\[\]{}"]', ' ', t)
    t = re.sub(r'[^\u0900-\u097Fa-zA-Z0-9\s,.?!\'-]', '', t)
    return " ".join(t.split()).strip()

async def _make_hindi_mp3(text: str, out_path: str):
    comm = edge_tts.Communicate(text, PRIMARY_VOICE, rate="+2%")
    await comm.save(out_path)

@app.route('/api/chat', methods=['POST'])
def chat_endpoint():
    data = request.json or {}
    user_msg = (data.get('message') or '').strip()
    if not user_msg:
        return jsonify({"reply": "Bolo jaan, kya karna hai?"})
    reply = f"Aapne kaha: {user_msg}. Server online hai."
    return jsonify({"reply": reply})

@app.route('/api/tts', methods=['GET'])
def tts_endpoint():
    text = request.args.get('text', '')
    clean_t = _clean_for_tts(text) or "Haan jaan, bolo."
    tmp_mp3 = os.path.join(tempfile.gettempdir(), f"anisha_mob_{abs(hash(clean_t)) % 100000}.mp3")
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(_make_hindi_mp3(clean_t, tmp_mp3))
    return Response(open(tmp_mp3, "rb"), mimetype="audio/mpeg")

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)