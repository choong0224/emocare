"""
EmoCare Modules
"""
from .auth import AuthModule
from .emotion_text import TextEmotionModule
from .emotion_face import FaceEmotionModule
from .dialogue import DialogueModule
from .speech import SpeechModule

__all__ = [
    'AuthModule',
    'TextEmotionModule', 
    'FaceEmotionModule',
    'DialogueModule',
    'SpeechModule'
]
