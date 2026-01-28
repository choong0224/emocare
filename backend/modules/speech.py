"""
Speech Interaction Module
Handles speech-to-text (STT) and text-to-speech (TTS) functionality
"""
import os
import tempfile
import base64
from io import BytesIO


class SpeechModule:
    """
    Provides speech recognition and text-to-speech capabilities
    """
    
    def __init__(self, language: str = 'en'):
        """
        Initialize the speech module
        
        Args:
            language: Language code (default 'en' for English)
        """
        self.language = language
        self.recognizer = None
        self.tts_engine = None
        self._initialize_stt()
        self._initialize_tts()
    
    def _initialize_stt(self):
        """Initialize speech-to-text engine"""
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.sr = sr
            print("Speech recognition initialized successfully")
        except ImportError:
            print("SpeechRecognition not installed. STT will not be available.")
            self.recognizer = None
    
    def _initialize_tts(self):
        """Initialize text-to-speech engine"""
        # Try pyttsx3 first (offline TTS)
        try:
            import pyttsx3
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)  # Speed
            self.tts_type = 'pyttsx3'
            print("pyttsx3 TTS initialized successfully")
            return
        except Exception as e:
            print(f"pyttsx3 initialization failed: {e}")
        
        # Fallback to gTTS (requires internet)
        try:
            from gtts import gTTS
            self.gtts = gTTS
            self.tts_type = 'gtts'
            print("gTTS initialized successfully")
        except ImportError:
            print("gTTS not installed. TTS will not be available.")
            self.tts_type = None
    
    def speech_to_text(self, audio_data=None, use_microphone: bool = True,
                       timeout: int = 5) -> dict:
        """
        Convert speech to text
        
        Args:
            audio_data: Audio data bytes (optional)
            use_microphone: Whether to capture from microphone
            timeout: Timeout in seconds for microphone capture
            
        Returns:
            dict with 'success', 'text', and 'error' keys
        """
        if self.recognizer is None:
            return {
                'success': False,
                'text': '',
                'error': 'Speech recognition not available'
            }
        
        try:
            if use_microphone:
                # Capture from microphone
                with self.sr.Microphone() as source:
                    print("Listening...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=timeout, 
                                                   phrase_time_limit=10)
            elif audio_data:
                # Use provided audio data
                audio = self.sr.AudioData(audio_data, sample_rate=16000, 
                                         sample_width=2)
            else:
                return {
                    'success': False,
                    'text': '',
                    'error': 'No audio source provided'
                }
            
            # Recognize speech using Google Speech Recognition
            text = self.recognizer.recognize_google(audio, language=self.language)
            
            return {
                'success': True,
                'text': text,
                'error': None
            }
            
        except self.sr.WaitTimeoutError:
            return {
                'success': False,
                'text': '',
                'error': 'No speech detected within timeout'
            }
        except self.sr.UnknownValueError:
            return {
                'success': False,
                'text': '',
                'error': 'Could not understand the audio'
            }
        except self.sr.RequestError as e:
            return {
                'success': False,
                'text': '',
                'error': f'Speech recognition service error: {e}'
            }
        except Exception as e:
            return {
                'success': False,
                'text': '',
                'error': f'Speech recognition failed: {e}'
            }
    
    def speech_to_text_from_file(self, audio_file_path: str) -> dict:
        """
        Convert speech from audio file to text
        
        Args:
            audio_file_path: Path to audio file (WAV format preferred)
            
        Returns:
            dict with 'success', 'text', and 'error' keys
        """
        if self.recognizer is None:
            return {
                'success': False,
                'text': '',
                'error': 'Speech recognition not available'
            }
        
        try:
            with self.sr.AudioFile(audio_file_path) as source:
                audio = self.recognizer.record(source)
            
            text = self.recognizer.recognize_google(audio, language=self.language)
            
            return {
                'success': True,
                'text': text,
                'error': None
            }
            
        except Exception as e:
            return {
                'success': False,
                'text': '',
                'error': f'Failed to process audio file: {e}'
            }
    
    def text_to_speech(self, text: str, save_to_file: bool = False,
                       output_path: str = None) -> dict:
        """
        Convert text to speech
        
        Args:
            text: Text to convert to speech
            save_to_file: Whether to save to file instead of playing
            output_path: Output file path (optional)
            
        Returns:
            dict with 'success', 'audio_path' or 'audio_data', and 'error' keys
        """
        if not text:
            return {
                'success': False,
                'error': 'No text provided'
            }
        
        if self.tts_type == 'pyttsx3':
            return self._tts_pyttsx3(text, save_to_file, output_path)
        elif self.tts_type == 'gtts':
            return self._tts_gtts(text, save_to_file, output_path)
        else:
            return {
                'success': False,
                'error': 'Text-to-speech not available'
            }
    
    def _tts_pyttsx3(self, text: str, save_to_file: bool, 
                     output_path: str) -> dict:
        """Use pyttsx3 for TTS"""
        try:
            if save_to_file:
                if output_path is None:
                    output_path = tempfile.mktemp(suffix='.mp3')
                self.tts_engine.save_to_file(text, output_path)
                self.tts_engine.runAndWait()
                return {
                    'success': True,
                    'audio_path': output_path,
                    'error': None
                }
            else:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
                return {
                    'success': True,
                    'played': True,
                    'error': None
                }
        except Exception as e:
            return {
                'success': False,
                'error': f'pyttsx3 TTS failed: {e}'
            }
    
    def _tts_gtts(self, text: str, save_to_file: bool, 
                  output_path: str) -> dict:
        """Use gTTS for TTS"""
        try:
            tts = self.gtts(text=text, lang=self.language)
            
            if save_to_file:
                if output_path is None:
                    output_path = tempfile.mktemp(suffix='.mp3')
                tts.save(output_path)
                return {
                    'success': True,
                    'audio_path': output_path,
                    'error': None
                }
            else:
                # Save to BytesIO and return as base64
                audio_buffer = BytesIO()
                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)
                audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
                return {
                    'success': True,
                    'audio_data': audio_base64,
                    'content_type': 'audio/mp3',
                    'error': None
                }
        except Exception as e:
            return {
                'success': False,
                'error': f'gTTS failed: {e}'
            }
    
    def get_audio_base64(self, text: str) -> dict:
        """
        Generate audio and return as base64 string (for web playback)
        
        Args:
            text: Text to convert to speech
            
        Returns:
            dict with 'success', 'audio_data', 'content_type', and 'error' keys
        """
        if self.tts_type == 'gtts':
            return self._tts_gtts(text, save_to_file=False, output_path=None)
        elif self.tts_type == 'pyttsx3':
            # pyttsx3 doesn't support direct BytesIO output, so save to temp file
            temp_path = tempfile.mktemp(suffix='.mp3')
            result = self._tts_pyttsx3(text, save_to_file=True, output_path=temp_path)
            if result['success']:
                with open(temp_path, 'rb') as f:
                    audio_base64 = base64.b64encode(f.read()).decode('utf-8')
                os.remove(temp_path)
                return {
                    'success': True,
                    'audio_data': audio_base64,
                    'content_type': 'audio/mp3',
                    'error': None
                }
            return result
        else:
            return {
                'success': False,
                'error': 'TTS not available'
            }
    
    def set_language(self, language: str):
        """Set the language for STT and TTS"""
        self.language = language
    
    def set_speech_rate(self, rate: int):
        """Set the speech rate for pyttsx3 TTS"""
        if self.tts_type == 'pyttsx3' and self.tts_engine:
            self.tts_engine.setProperty('rate', rate)
