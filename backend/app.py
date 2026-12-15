
from flask import Flask, request, jsonify
from flask_cors import CORS

from ai_engine import get_ai_response, transcribe_audio

app = Flask(__name__)
CORS(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to AskBot API!",
        "status": "running"
    })


def process_request():
    data = request.get_json(silent=True) or {}

    history = data.get("history", [])
    language = data.get("language", "Auto")
    length = data.get("length", "Balanced")
    tone = data.get("tone", "Friendly")
    mode = data.get("mode")

    if not isinstance(history, list) or not history:
        return jsonify({
            "error": "Conversation history is required."
        }), 400

    if len(history) > 50:
        return jsonify({
            "error": "Conversation is too long. Please clear the chat."
        }), 400

    for message in history:
        if not isinstance(message, dict):
            return jsonify({"error": "Invalid message format."}), 400

        if message.get("role") not in ("user", "assistant"):
            return jsonify({"error": "Invalid message role."}), 400

        if not isinstance(message.get("text"), str):
            return jsonify({"error": "Invalid message text."}), 400

    try:
        reply = get_ai_response(
            history=history,
            language=language,
            length=length,
            tone=tone,
            mode=mode
        )

        return jsonify({
            "reply": reply,
            "lang": language_code(language),
            "followups": [
                "Can you explain this with an example?",
                "Can you explain this in simpler words?"
            ]
        }), 200

    except Exception:
        app.logger.exception("AI request failed")
        return jsonify({
            "error": "AskBot couldn't generate a response. Please try again."
        }), 500


def language_code(language):
    codes = {
        "English": "en-IN",
        "Hindi": "hi-IN",
        "Marathi": "mr-IN",
        "Hinglish": "hi-IN",
        "Gujarati": "gu-IN",
        "Tamil": "ta-IN",
        "Telugu": "te-IN",
        "Bengali": "bn-IN",
        "Spanish": "es-ES",
        "French": "fr-FR"
    }

    return codes.get(language, "en-IN")


@app.route("/api/chat", methods=["POST"])
def chat():
    return process_request()


@app.route("/api/explain", methods=["POST"])
def explain():
    return process_request()


@app.route("/api/transcribe", methods=["POST"])
def transcribe():
    try:
        audio = request.files.get("audio")

        if audio is None:
            return jsonify({
                "error": "Please record your voice first."
            }), 400

        audio_bytes = audio.read()

        if not audio_bytes:
            return jsonify({
                "error": "The audio recording is empty."
            }), 400

        if len(audio_bytes) > 10 * 1024 * 1024:
            return jsonify({
                "error": "Recording is too large."
            }), 413

        text = transcribe_audio(
            audio_bytes,
            audio.mimetype or "audio/wav"
        )

        if not text:
            return jsonify({
                "error": "No speech detected. Please record again."
            }), 400

        return jsonify({"text": text}), 200

    except Exception:
        app.logger.exception("Audio transcription failed")
        return jsonify({
            "error": "Voice transcription failed. Please try again."
        }), 500

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "message": "AskBot backend is running"
    }), 200



if __name__ == "__main__":
    app.run(debug=True, port=5000)
