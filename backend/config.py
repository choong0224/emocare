"""
EmoCare Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'emocare-secret-key-2024')
    DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///emocare.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # AI Model Settings
    TEXT_EMOTION_MODEL = "j-hartmann/emotion-english-distilroberta-base"
    
    # Emotion Categories
    EMOTION_LABELS = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise']
    
    # Response Settings
    MAX_RESPONSE_LENGTH = 500
    
    # Speech Settings
    SPEECH_LANGUAGE = 'en'
    TTS_LANGUAGE = 'en'
