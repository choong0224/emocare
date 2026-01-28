"""
Text Emotion Recognition Module
Uses NLP to analyze emotional content in user messages
"""
import re

# Try to import transformers (optional)
try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Note: transformers not installed. Using keyword-based emotion detection.")


class TextEmotionModule:
    """
    Analyzes text to detect emotional content using transformer models
    """
    
    # Emotion labels mapping
    EMOTION_LABELS = {
        'anger': 'angry',
        'disgust': 'disgust', 
        'fear': 'fear',
        'joy': 'happy',
        'neutral': 'neutral',
        'sadness': 'sad',
        'surprise': 'surprise'
    }
    
    # Keywords for simple emotion detection (fallback)
    EMOTION_KEYWORDS = {
        'happy': ['happy', 'glad', 'joy', 'excited', 'great', 'wonderful', 'amazing', 'love', 'fantastic', 'blessed'],
        'sad': ['sad', 'unhappy', 'depressed', 'down', 'upset', 'crying', 'tears', 'miserable', 'heartbroken', 'lonely'],
        'angry': ['angry', 'mad', 'furious', 'annoyed', 'frustrated', 'irritated', 'hate', 'rage'],
        'fear': ['afraid', 'scared', 'terrified', 'anxious', 'worried', 'nervous', 'panic', 'fear'],
        'surprise': ['surprised', 'shocked', 'amazed', 'astonished', 'unexpected', 'wow'],
        'disgust': ['disgusted', 'gross', 'awful', 'terrible', 'horrible']
    }
    
    def __init__(self, use_transformer: bool = True):
        """
        Initialize the text emotion module
        
        Args:
            use_transformer: Whether to use transformer model (requires more resources)
        """
        self.use_transformer = use_transformer and TRANSFORMERS_AVAILABLE
        self.classifier = None
        
        if self.use_transformer:
            try:
                # Load pre-trained emotion classification model
                self.classifier = pipeline(
                    "text-classification",
                    model="j-hartmann/emotion-english-distilroberta-base",
                    top_k=None
                )
                print("Transformer model loaded successfully")
            except Exception as e:
                print(f"Failed to load transformer model: {e}")
                print("Falling back to keyword-based detection")
                self.use_transformer = False
        else:
            print("Using keyword-based emotion detection (lightweight mode)")
    
    def analyze(self, text: str) -> dict:
        """
        Analyze the emotional content of text
        
        Args:
            text: The text message to analyze
            
        Returns:
            dict containing:
                - primary_emotion: The dominant emotion
                - confidence: Confidence score (0-1)
                - all_emotions: Dict of all emotion scores
        """
        if not text or not text.strip():
            return {
                'primary_emotion': 'neutral',
                'confidence': 1.0,
                'all_emotions': {'neutral': 1.0}
            }
        
        # Clean the text
        cleaned_text = self._preprocess(text)
        
        if self.use_transformer and self.classifier:
            return self._analyze_with_transformer(cleaned_text)
        else:
            return self._analyze_with_keywords(cleaned_text)
    
    def _preprocess(self, text: str) -> str:
        """Clean and preprocess text"""
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    def _analyze_with_transformer(self, text: str) -> dict:
        """Use transformer model for emotion detection"""
        try:
            results = self.classifier(text)[0]
            
            # Convert to our format
            all_emotions = {}
            for result in results:
                label = self.EMOTION_LABELS.get(result['label'], result['label'])
                all_emotions[label] = result['score']
            
            # Find primary emotion
            primary = max(results, key=lambda x: x['score'])
            primary_emotion = self.EMOTION_LABELS.get(primary['label'], primary['label'])
            
            return {
                'primary_emotion': primary_emotion,
                'confidence': primary['score'],
                'all_emotions': all_emotions
            }
        except Exception as e:
            print(f"Transformer analysis failed: {e}")
            return self._analyze_with_keywords(text)
    
    def _analyze_with_keywords(self, text: str) -> dict:
        """Fallback keyword-based emotion detection"""
        emotion_scores = {emotion: 0 for emotion in self.EMOTION_KEYWORDS.keys()}
        emotion_scores['neutral'] = 0.3  # Default neutral score
        
        words = text.split()
        total_matches = 0
        
        for emotion, keywords in self.EMOTION_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text:
                    emotion_scores[emotion] += 1
                    total_matches += 1
        
        # Normalize scores
        if total_matches > 0:
            for emotion in emotion_scores:
                if emotion != 'neutral':
                    emotion_scores[emotion] /= total_matches
        
        # Find primary emotion
        primary_emotion = max(emotion_scores, key=emotion_scores.get)
        confidence = emotion_scores[primary_emotion]
        
        # If no strong emotion detected, default to neutral
        if confidence < 0.3:
            primary_emotion = 'neutral'
            confidence = 0.5
        
        return {
            'primary_emotion': primary_emotion,
            'confidence': min(confidence, 1.0),
            'all_emotions': emotion_scores
        }
    
    def get_emotion_intensity(self, text: str) -> str:
        """
        Determine the intensity of the emotion (low, medium, high)
        """
        # Check for intensifiers
        intensifiers = ['very', 'extremely', 'really', 'so', 'absolutely', 'totally']
        diminishers = ['slightly', 'a bit', 'somewhat', 'kind of', 'a little']
        
        text_lower = text.lower()
        
        for word in intensifiers:
            if word in text_lower:
                return 'high'
        
        for phrase in diminishers:
            if phrase in text_lower:
                return 'low'
        
        return 'medium'
