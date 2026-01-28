"""
Facial Emotion Recognition Module
Uses computer vision to detect emotions from facial expressions
"""
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

# Check if FER is available (optional dependency)
FER_AVAILABLE = False
try:
    from fer import FER
    FER_AVAILABLE = True
except ImportError:
    print("Note: FER not installed. Using basic face detection only.")


class FaceEmotionModule:
    """
    Detects emotions from facial expressions using OpenCV and deep learning
    """
    
    EMOTION_LABELS = ['angry', 'disgust', 'fear', 'happy', 'neutral', 'sad', 'surprise']
    
    def __init__(self):
        """Initialize the face emotion module"""
        self.face_cascade = None
        self.emotion_model = None
        self._load_models()
    
    def _load_models(self):
        """Load face detection and emotion classification models"""
        self.use_fer = False
        self.emotion_detector = None
        
        try:
            # Load Haar cascade for face detection
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                print("Warning: Could not load face cascade classifier")
            else:
                print("Face detection model loaded successfully")
            
            # Try to load FER (Facial Expression Recognition) model if available
            if FER_AVAILABLE:
                try:
                    self.emotion_detector = FER(mtcnn=False)  # mtcnn=False for faster loading
                    self.use_fer = True
                    print("FER emotion detector loaded successfully")
                except Exception as e:
                    print(f"FER initialization failed: {e}")
                    print("Using basic face detection only")
                    self.use_fer = False
            else:
                print("Using basic face detection (FER not installed)")
                
        except Exception as e:
            print(f"Error loading models: {e}")
            self.face_cascade = None
    
    def analyze_frame(self, frame: np.ndarray) -> dict:
        """
        Analyze a video frame for facial emotions
        
        Args:
            frame: OpenCV image (BGR format)
            
        Returns:
            dict containing:
                - face_detected: Boolean
                - primary_emotion: Detected emotion
                - confidence: Confidence score
                - all_emotions: Dict of all emotion scores
                - face_location: Bounding box of detected face
        """
        if frame is None:
            return self._no_face_result()
        
        try:
            if self.use_fer:
                return self._analyze_with_fer(frame)
            else:
                return self._analyze_basic(frame)
        except Exception as e:
            print(f"Error analyzing frame: {e}")
            return self._no_face_result()
    
    def analyze_base64_image(self, base64_string: str) -> dict:
        """
        Analyze a base64 encoded image
        
        Args:
            base64_string: Base64 encoded image string
            
        Returns:
            Emotion analysis result
        """
        try:
            # Remove data URL prefix if present
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            
            # Decode base64 to image
            image_data = base64.b64decode(base64_string)
            image = Image.open(BytesIO(image_data))
            
            # Convert to OpenCV format (BGR)
            frame = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            return self.analyze_frame(frame)
            
        except Exception as e:
            print(f"Error processing base64 image: {e}")
            return self._no_face_result()
    
    def _analyze_with_fer(self, frame: np.ndarray) -> dict:
        """Use FER library for emotion detection"""
        try:
            # Analyze emotions
            result = self.emotion_detector.detect_emotions(frame)
            
            if not result:
                return self._no_face_result()
            
            # Get the first detected face
            face_data = result[0]
            emotions = face_data['emotions']
            box = face_data['box']
            
            # Find primary emotion
            primary_emotion = max(emotions, key=emotions.get)
            confidence = emotions[primary_emotion]
            
            return {
                'face_detected': True,
                'primary_emotion': primary_emotion,
                'confidence': confidence,
                'all_emotions': emotions,
                'face_location': {
                    'x': box[0],
                    'y': box[1],
                    'width': box[2],
                    'height': box[3]
                }
            }
            
        except Exception as e:
            print(f"FER analysis failed: {e}")
            return self._analyze_basic(frame)
    
    def _analyze_basic(self, frame: np.ndarray) -> dict:
        """Basic face detection without emotion (fallback)"""
        if self.face_cascade is None:
            return self._no_face_result()
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        if len(faces) == 0:
            return self._no_face_result()
        
        # Get the largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        
        # Without a trained emotion model, return neutral with face detected
        return {
            'face_detected': True,
            'primary_emotion': 'neutral',
            'confidence': 0.5,
            'all_emotions': {emotion: 0.14 for emotion in self.EMOTION_LABELS},
            'face_location': {
                'x': int(x),
                'y': int(y),
                'width': int(w),
                'height': int(h)
            }
        }
    
    def _no_face_result(self) -> dict:
        """Return result when no face is detected"""
        return {
            'face_detected': False,
            'primary_emotion': None,
            'confidence': 0.0,
            'all_emotions': {},
            'face_location': None
        }
    
    def start_camera(self, camera_id: int = 0):
        """
        Start video capture from camera
        
        Args:
            camera_id: Camera device ID
            
        Returns:
            OpenCV VideoCapture object
        """
        return cv2.VideoCapture(camera_id)
    
    def capture_frame(self, cap: cv2.VideoCapture) -> np.ndarray:
        """
        Capture a single frame from video capture
        
        Args:
            cap: OpenCV VideoCapture object
            
        Returns:
            Frame as numpy array or None
        """
        ret, frame = cap.read()
        return frame if ret else None
    
    def release_camera(self, cap: cv2.VideoCapture):
        """Release video capture"""
        if cap:
            cap.release()


def combine_emotions(text_emotion: dict, face_emotion: dict, 
                     text_weight: float = 0.6, face_weight: float = 0.4) -> dict:
    """
    Combine text and facial emotion analysis results
    
    Args:
        text_emotion: Result from TextEmotionModule
        face_emotion: Result from FaceEmotionModule
        text_weight: Weight for text emotion (default 0.6)
        face_weight: Weight for face emotion (default 0.4)
        
    Returns:
        Combined emotion analysis
    """
    # If no face detected, use text emotion only
    if not face_emotion.get('face_detected', False):
        return {
            'primary_emotion': text_emotion.get('primary_emotion', 'neutral'),
            'confidence': text_emotion.get('confidence', 0.5),
            'source': 'text_only',
            'text_emotion': text_emotion.get('primary_emotion'),
            'face_emotion': None
        }
    
    # Get emotions from both sources
    text_primary = text_emotion.get('primary_emotion', 'neutral')
    face_primary = face_emotion.get('primary_emotion', 'neutral')
    text_conf = text_emotion.get('confidence', 0.5)
    face_conf = face_emotion.get('confidence', 0.5)
    
    # If both agree, high confidence
    if text_primary == face_primary:
        combined_conf = (text_conf * text_weight + face_conf * face_weight) * 1.2
        return {
            'primary_emotion': text_primary,
            'confidence': min(combined_conf, 1.0),
            'source': 'both_agree',
            'text_emotion': text_primary,
            'face_emotion': face_primary
        }
    
    # If they disagree, weighted decision
    text_score = text_conf * text_weight
    face_score = face_conf * face_weight
    
    if text_score >= face_score:
        primary = text_primary
        conf = text_score
    else:
        primary = face_primary
        conf = face_score
    
    return {
        'primary_emotion': primary,
        'confidence': conf,
        'source': 'weighted',
        'text_emotion': text_primary,
        'face_emotion': face_primary
    }
