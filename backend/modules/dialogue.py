"""
Semantic Understanding and Dialogue Module
Generates empathetic responses based on user input and detected emotions
"""
import random
from typing import Optional


class DialogueModule:
    """
    Generates contextual and empathetic responses based on
    user messages and detected emotional states
    """
    
    # Empathetic response templates organized by emotion
    RESPONSE_TEMPLATES = {
        'happy': {
            'acknowledgment': [
                "It's wonderful to hear that you're feeling happy! 😊",
                "That's great! I'm glad you're in good spirits.",
                "Your positive energy is contagious!",
                "It makes me happy to see you feeling good!"
            ],
            'follow_up': [
                "What's making you feel so good today?",
                "Would you like to share what's bringing you joy?",
                "Tell me more about what's going well!",
                "I'd love to hear what's making you smile."
            ],
            'support': [
                "Keep embracing those positive moments!",
                "Cherish this feeling and carry it with you.",
                "You deserve all this happiness!",
                "May this joy stay with you."
            ]
        },
        'sad': {
            'acknowledgment': [
                "I'm sorry to hear you're feeling down. I'm here for you.",
                "It sounds like you're going through a tough time.",
                "I can sense that you're feeling sad, and that's okay.",
                "Your feelings are valid. It's okay to feel this way."
            ],
            'follow_up': [
                "Would you like to talk about what's troubling you?",
                "I'm here to listen if you want to share.",
                "Sometimes it helps to express what's on your mind.",
                "What's weighing on your heart?"
            ],
            'support': [
                "Remember, difficult times don't last forever.",
                "Take things one step at a time. You're stronger than you know.",
                "It's okay to not be okay. Be gentle with yourself.",
                "Would you like some suggestions for feeling better?",
                "Consider taking a deep breath and giving yourself some compassion."
            ]
        },
        'angry': {
            'acknowledgment': [
                "I can understand feeling frustrated. Your feelings are valid.",
                "It sounds like something has really upset you.",
                "I hear your frustration. That sounds really challenging.",
                "It's okay to feel angry sometimes."
            ],
            'follow_up': [
                "Would you like to talk about what's bothering you?",
                "What happened that made you feel this way?",
                "I'm here to listen without judgment.",
                "Sometimes expressing our frustrations can help."
            ],
            'support': [
                "Try taking a few deep breaths to help calm your mind.",
                "It might help to step away for a moment if you can.",
                "Your feelings matter. Let's work through this together.",
                "Remember, it's okay to feel angry, but let's find healthy ways to cope.",
                "Would you like to try a quick breathing exercise?"
            ]
        },
        'fear': {
            'acknowledgment': [
                "It sounds like you're feeling anxious or worried.",
                "I understand that things can feel overwhelming sometimes.",
                "Your concerns are valid, and I'm here to help.",
                "Feeling scared is a natural response. You're not alone."
            ],
            'follow_up': [
                "What's causing you to feel worried?",
                "Would you like to share what's on your mind?",
                "Sometimes talking about our fears can make them feel smaller.",
                "What would help you feel safer right now?"
            ],
            'support': [
                "Let's take a moment to breathe together.",
                "Focus on the present moment. You're safe right now.",
                "Try grounding yourself by focusing on things around you.",
                "Remember, you've overcome challenges before.",
                "One step at a time. You don't have to face everything at once."
            ]
        },
        'surprise': {
            'acknowledgment': [
                "Wow, that sounds unexpected!",
                "That must have caught you off guard!",
                "Surprises can be quite overwhelming sometimes.",
                "I can sense something unexpected happened."
            ],
            'follow_up': [
                "Tell me more about what happened!",
                "How are you feeling about this surprise?",
                "Was it a good surprise or a challenging one?",
                "I'd love to hear the details!"
            ],
            'support': [
                "Take a moment to process what happened.",
                "Unexpected events can be opportunities for growth.",
                "How can I help you navigate this situation?",
                "Life is full of surprises - let's embrace them together."
            ]
        },
        'disgust': {
            'acknowledgment': [
                "That sounds really unpleasant.",
                "I can understand why that would be off-putting.",
                "Some things can really be hard to accept.",
                "It makes sense that you'd feel that way."
            ],
            'follow_up': [
                "What made you feel this way?",
                "Would you like to talk about what happened?",
                "Sometimes it helps to express these feelings.",
                "I'm here to listen."
            ],
            'support': [
                "Let's try to focus on more positive things.",
                "Is there something I can do to help?",
                "Try to shift your focus to something more pleasant.",
                "Remember, this feeling will pass."
            ]
        },
        'neutral': {
            'acknowledgment': [
                "I'm here and ready to chat with you.",
                "Hello! How can I help you today?",
                "I'm listening. What's on your mind?",
                "Thanks for reaching out!"
            ],
            'follow_up': [
                "What would you like to talk about?",
                "How are you feeling today?",
                "Is there anything specific on your mind?",
                "Feel free to share anything with me."
            ],
            'support': [
                "I'm here whenever you need someone to talk to.",
                "Remember, I'm always here to listen.",
                "Take your time - there's no rush.",
                "What can I do to make your day better?"
            ]
        }
    }
    
    # Coping strategies and resources
    COPING_STRATEGIES = {
        'breathing': [
            "Try the 4-7-8 breathing technique: Breathe in for 4 seconds, hold for 7, exhale for 8.",
            "Take 5 deep breaths, focusing on each inhale and exhale.",
            "Box breathing can help: breathe in 4 counts, hold 4, out 4, hold 4."
        ],
        'grounding': [
            "Try the 5-4-3-2-1 technique: Notice 5 things you see, 4 you hear, 3 you feel, 2 you smell, 1 you taste.",
            "Focus on the feeling of your feet on the ground.",
            "Hold something cold or textured and focus on the sensation."
        ],
        'activity': [
            "A short walk might help clear your mind.",
            "Try listening to some calming music.",
            "Writing down your thoughts can be therapeutic.",
            "Consider doing some light stretching."
        ]
    }
    
    def __init__(self):
        """Initialize the dialogue module"""
        self.conversation_history = []
    
    def generate_response(self, user_message: str, emotion: str, 
                         confidence: float = 0.5,
                         include_coping: bool = False) -> str:
        """
        Generate an empathetic response based on user message and detected emotion
        
        Args:
            user_message: The user's input message
            emotion: Detected emotion (happy, sad, angry, fear, surprise, disgust, neutral)
            confidence: Confidence level of emotion detection
            include_coping: Whether to include coping strategies
            
        Returns:
            Generated response string
        """
        # Normalize emotion
        emotion = emotion.lower() if emotion else 'neutral'
        if emotion not in self.RESPONSE_TEMPLATES:
            emotion = 'neutral'
        
        templates = self.RESPONSE_TEMPLATES[emotion]
        
        # Build response
        response_parts = []
        
        # Always include acknowledgment
        response_parts.append(random.choice(templates['acknowledgment']))
        
        # Add follow-up for conversation flow
        if confidence > 0.6:
            response_parts.append(random.choice(templates['follow_up']))
        else:
            response_parts.append(random.choice(templates['support']))
        
        # Add coping strategy for negative emotions
        if include_coping and emotion in ['sad', 'angry', 'fear']:
            strategy_type = random.choice(list(self.COPING_STRATEGIES.keys()))
            response_parts.append("\n\n💡 Suggestion: " + 
                                random.choice(self.COPING_STRATEGIES[strategy_type]))
        
        response = " ".join(response_parts)
        
        # Store in conversation history
        self.conversation_history.append({
            'user': user_message,
            'emotion': emotion,
            'response': response
        })
        
        return response
    
    def detect_intent(self, message: str) -> str:
        """
        Detect the intent of the user's message
        
        Args:
            message: User's message
            
        Returns:
            Intent category (greeting, venting, question, seeking_help, casual)
        """
        message_lower = message.lower()
        
        # Greeting detection
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening']
        if any(greeting in message_lower for greeting in greetings):
            return 'greeting'
        
        # Question detection
        if '?' in message or any(q in message_lower for q in ['what', 'how', 'why', 'when', 'where', 'can you']):
            return 'question'
        
        # Seeking help
        help_words = ['help', 'advice', 'suggest', 'recommend', 'should i', 'what do i do']
        if any(word in message_lower for word in help_words):
            return 'seeking_help'
        
        # Venting/sharing
        venting_words = ['i feel', 'i am', "i'm", 'feeling', 'today was', 'just wanted to']
        if any(word in message_lower for word in venting_words):
            return 'venting'
        
        return 'casual'
    
    def get_greeting_response(self) -> str:
        """Get a greeting response"""
        greetings = [
            "Hello! I'm EmoCare, your emotional support companion. How are you feeling today?",
            "Hi there! I'm here to listen and support you. What's on your mind?",
            "Hey! Welcome to EmoCare. I'm here to chat whenever you need someone to talk to.",
            "Hello! It's nice to meet you. How can I help you today?"
        ]
        return random.choice(greetings)
    
    def get_context_aware_response(self, user_message: str, emotion: str,
                                   intent: Optional[str] = None) -> str:
        """
        Generate a context-aware response considering message intent and emotion
        
        Args:
            user_message: User's message
            emotion: Detected emotion
            intent: Detected intent (optional, will be detected if not provided)
            
        Returns:
            Contextual response
        """
        if intent is None:
            intent = self.detect_intent(user_message)
        
        if intent == 'greeting':
            return self.get_greeting_response()
        
        # Include coping strategies for seeking_help intent
        include_coping = intent == 'seeking_help'
        
        return self.generate_response(user_message, emotion, 
                                      include_coping=include_coping)
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> list:
        """Get conversation history"""
        return self.conversation_history
