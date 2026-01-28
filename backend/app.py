"""
EmoCare - Emotional-Aware Chatbot
Main Flask Application
"""
from flask import Flask, request, jsonify, session
from flask_cors import CORS
import uuid
import sys
import os
import time
import base64
import tempfile
import wave
import contextlib

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from database import db, init_db, User, Conversation, Message
from modules.auth import AuthModule
from modules.emotion_text import TextEmotionModule
from modules.emotion_face import FaceEmotionModule, combine_emotions
from modules.dialogue import DialogueModule
from modules.speech import SpeechModule

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize database
init_db(app)

# Initialize modules (lazy loading for performance)
text_emotion_module = None
face_emotion_module = None
dialogue_module = None
speech_module = None


def get_text_emotion_module():
    global text_emotion_module
    if text_emotion_module is None:
        text_emotion_module = TextEmotionModule(use_transformer=False)  # Use keyword-based for faster startup
    return text_emotion_module


def get_face_emotion_module():
    global face_emotion_module
    if face_emotion_module is None:
        face_emotion_module = FaceEmotionModule()
    return face_emotion_module


def get_dialogue_module():
    global dialogue_module
    if dialogue_module is None:
        dialogue_module = DialogueModule()
    return dialogue_module


def get_speech_module():
    global speech_module
    if speech_module is None:
        speech_module = SpeechModule()
    return speech_module


# ==================== Health Check ====================
@app.route("/")
def home():
    return jsonify({
        "status": "running",
        "name": "EmoCare API",
        "version": "1.0.0",
        "message": "Emotional-Aware Chatbot Backend is running!"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


# ==================== Authentication Routes ====================
@app.route("/api/auth/register", methods=["POST"])
def register():
    """Register a new user"""
    data = request.json
    
    if not all(k in data for k in ['username', 'email', 'password']):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
    
    result = AuthModule.register(
        username=data['username'],
        email=data['email'],
        password=data['password']
    )
    
    status_code = 201 if result['success'] else 400
    return jsonify(result), status_code


@app.route("/api/auth/login", methods=["POST"])
def login():
    """Login user"""
    data = request.json
    
    if not all(k in data for k in ['email', 'password']):
        return jsonify({"success": False, "message": "Missing email or password"}), 400
    
    result = AuthModule.login(
        email=data['email'],
        password=data['password']
    )
    
    if result['success']:
        session['user_id'] = result['user']['id']
        session['session_id'] = str(uuid.uuid4())
    
    status_code = 200 if result['success'] else 401
    return jsonify(result), status_code


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    """Logout user"""
    session.clear()
    return jsonify({"success": True, "message": "Logged out successfully"})


# ==================== Chat Routes ====================
@app.route("/api/chat", methods=["POST"])
def chat():
    """
    Main chat endpoint
    Accepts text message and optional face image for emotion analysis
    """
    start_time = time.perf_counter()
    data = request.json
    
    if not data or 'message' not in data:
        return jsonify({"success": False, "error": "No message provided"}), 400
    
    user_message = data['message']
    face_image = data.get('face_image')  # Base64 encoded image (optional)
    
    # Get modules
    text_module = get_text_emotion_module()
    face_module = get_face_emotion_module()
    dialogue = get_dialogue_module()
    
    # Analyze text emotion
    text_emotion = text_module.analyze(user_message)
    
    # Analyze face emotion if image provided
    if face_image:
        face_emotion = face_module.analyze_base64_image(face_image)
    else:
        face_emotion = {'face_detected': False}
    
    # Combine emotions
    combined = combine_emotions(text_emotion, face_emotion)
    primary_emotion = combined['primary_emotion']
    
    # Detect intent
    intent = dialogue.detect_intent(user_message)
    
    # Generate response
    response = dialogue.get_context_aware_response(
        user_message=user_message,
        emotion=primary_emotion,
        intent=intent
    )
    
    # Get emotion intensity
    intensity = text_module.get_emotion_intensity(user_message)
    
    # Prepare result
    result = {
        "success": True,
        "reply": response,
        "emotion_analysis": {
            "text_emotion": text_emotion['primary_emotion'],
            "text_confidence": text_emotion['confidence'],
            "face_emotion": face_emotion.get('primary_emotion'),
            "face_detected": face_emotion.get('face_detected', False),
            "combined_emotion": primary_emotion,
            "confidence": combined['confidence'],
            "intensity": intensity,
            "source": combined.get('source', 'text_only')
        },
        "intent": intent
    }
    
    result["processing_ms"] = round((time.perf_counter() - start_time) * 1000, 2)
    return jsonify(result)


@app.route("/api/chat/simple", methods=["POST"])
def chat_simple():
    """Simple chat endpoint (text only, no emotion analysis)"""
    start_time = time.perf_counter()
    data = request.json
    
    if not data or 'message' not in data:
        return jsonify({"success": False, "error": "No message provided"}), 400
    
    user_message = data['message']
    
    # Get modules
    text_module = get_text_emotion_module()
    dialogue = get_dialogue_module()
    
    # Analyze emotion
    emotion = text_module.analyze(user_message)
    
    # Generate response
    response = dialogue.generate_response(
        user_message=user_message,
        emotion=emotion['primary_emotion'],
        confidence=emotion['confidence']
    )
    
    return jsonify({
        "success": True,
        "reply": response,
        "emotion": emotion['primary_emotion'],
        "processing_ms": round((time.perf_counter() - start_time) * 1000, 2)
    })


# ==================== Emotion Analysis Routes ====================
@app.route("/api/emotion/text", methods=["POST"])
def analyze_text_emotion():
    """Analyze emotion from text"""
    start_time = time.perf_counter()
    data = request.json
    
    if not data or 'text' not in data:
        return jsonify({"success": False, "error": "No text provided"}), 400
    
    text_module = get_text_emotion_module()
    result = text_module.analyze(data['text'])
    
    return jsonify({
        "success": True,
        "emotion": result['primary_emotion'],
        "confidence": result['confidence'],
        "all_emotions": result['all_emotions'],
        "processing_ms": round((time.perf_counter() - start_time) * 1000, 2)
    })


@app.route("/api/emotion/face", methods=["POST"])
def analyze_face_emotion():
    """Analyze emotion from face image"""
    start_time = time.perf_counter()
    data = request.json
    
    if not data or 'image' not in data:
        return jsonify({"success": False, "error": "No image provided"}), 400
    
    face_module = get_face_emotion_module()
    result = face_module.analyze_base64_image(data['image'])
    
    return jsonify({
        "success": True,
        "face_detected": result['face_detected'],
        "emotion": result.get('primary_emotion'),
        "confidence": result.get('confidence'),
        "all_emotions": result.get('all_emotions', {}),
        "face_location": result.get('face_location'),
        "processing_ms": round((time.perf_counter() - start_time) * 1000, 2)
    })


# ==================== Speech Routes ====================
@app.route("/api/speech/tts", methods=["POST"])
def text_to_speech():
    """Convert text to speech and return audio"""
    start_time = time.perf_counter()
    data = request.json
    
    if not data or 'text' not in data:
        return jsonify({"success": False, "error": "No text provided"}), 400
    
    speech = get_speech_module()
    result = speech.get_audio_base64(data['text'])
    
    if isinstance(result, dict):
        result["processing_ms"] = round((time.perf_counter() - start_time) * 1000, 2)
        return jsonify(result)
    return jsonify({"success": False, "error": "TTS failed", "processing_ms": round((time.perf_counter() - start_time) * 1000, 2)})


@app.route("/api/speech/stt", methods=["POST"])
def speech_to_text():
    """Convert audio (base64) to text"""
    start_time = time.perf_counter()
    data = request.json

    if not data or "audio_base64" not in data:
        return jsonify({"success": False, "error": "No audio provided"}), 400

    audio_b64 = data["audio_base64"]
    max_seconds = data.get("max_seconds", 3)

    speech = get_speech_module()

    try:
        audio_bytes = base64.b64decode(audio_b64)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_in:
            tmp_in.write(audio_bytes)
            tmp_in_path = tmp_in.name

        trimmed_path = tmp_in_path
        try:
            with contextlib.closing(wave.open(tmp_in_path, "rb")) as wav_in:
                frame_rate = wav_in.getframerate()
                max_frames = int(frame_rate * max_seconds)
                frames = wav_in.readframes(max_frames)
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_out:
                    with contextlib.closing(wave.open(tmp_out, "wb")) as wav_out:
                        wav_out.setnchannels(wav_in.getnchannels())
                        wav_out.setsampwidth(wav_in.getsampwidth())
                        wav_out.setframerate(frame_rate)
                        wav_out.writeframes(frames)
                    trimmed_path = tmp_out.name
        except wave.Error:
            # If not WAV, fallback to original file
            trimmed_path = tmp_in_path

        result = speech.speech_to_text_from_file(trimmed_path)
    finally:
        for path in [locals().get("tmp_in_path"), locals().get("trimmed_path")]:
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    if isinstance(result, dict):
        result["processing_ms"] = round((time.perf_counter() - start_time) * 1000, 2)
        return jsonify(result)
    return jsonify({"success": False, "error": "STT failed", "processing_ms": round((time.perf_counter() - start_time) * 1000, 2)})


# ==================== Conversation History Routes ====================
@app.route("/api/conversations", methods=["GET"])
def get_conversations():
    """Get user's conversation history"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"success": False, "error": "Not authenticated"}), 401
    
    conversations = Conversation.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        "success": True,
        "conversations": [
            {
                "id": c.id,
                "session_id": c.session_id,
                "created_at": c.created_at.isoformat(),
                "message_count": len(c.messages)
            }
            for c in conversations
        ]
    })


# ==================== Error Handlers ====================
@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"success": False, "error": "Internal server error"}), 500


# ==================== Main ====================
if __name__ == "__main__":
    print("=" * 50)
    print("EmoCare - Emotional-Aware Chatbot")
    print("=" * 50)
    print("Starting Flask server...")
    print("API available at: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
