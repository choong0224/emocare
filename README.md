# EmoCare - Emotional-Aware Chatbot

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.29-red.svg)

## Overview

EmoCare is an emotional-aware chatbot system that provides empathetic support by analyzing both textual and facial emotions. The system uses Natural Language Processing (NLP) and Computer Vision to understand users' emotional states and generate appropriate, supportive responses.

## Features

- **Text Emotion Recognition**: Analyzes user messages to detect emotions using NLP
- **Facial Emotion Recognition**: Detects emotions from facial expressions using computer vision
- **Multimodal Emotion Fusion**: Combines text and facial emotion analysis for accurate detection
- **Empathetic Response Generation**: Generates contextual, supportive responses
- **Speech Interaction**: Speech-to-text and text-to-speech capabilities
- **User Authentication**: Secure user registration and login system

## Project Structure

```
FYP ##/
├── backend/
│   ├── app.py                    # Main Flask application
│   ├── config.py                 # Configuration settings
│   ├── database.py               # Database models and setup
│   └── modules/
│       ├── __init__.py
│       ├── auth.py               # Authentication module
│       ├── emotion_text.py       # Text emotion recognition
│       ├── emotion_face.py       # Facial emotion recognition
│       ├── dialogue.py           # Dialogue generation
│       └── speech.py             # Speech interaction
├── frontend/
│   └── app.py                    # Streamlit frontend
├── requirements.txt              # Python dependencies
└── README.md                     # Project documentation
```

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Webcam (for facial emotion detection)
- Microphone (for speech input)

### Setup

1. Clone or download the project:
```bash
cd "c:\FYP ##"
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. (Optional) Download NLTK data:
```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
```

## Running the Application

### Start the Backend Server

```bash
cd backend
python app.py
```

The Flask API will be available at: `http://localhost:5000`

### Start the Frontend (in a new terminal)

```bash
cd frontend
streamlit run app.py
```

The Streamlit app will open in your browser at: `http://localhost:8501`

## API Endpoints

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/register` | POST | Register new user |
| `/api/auth/login` | POST | User login |
| `/api/auth/logout` | POST | User logout |

### Chat

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/chat` | POST | Main chat with emotion analysis |
| `/api/chat/simple` | POST | Simple text-only chat |

### Emotion Analysis

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/emotion/text` | POST | Analyze text emotion |
| `/api/emotion/face` | POST | Analyze face emotion |

### Speech

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/speech/tts` | POST | Text to speech |

## Usage Example

### API Request (Chat)

```python
import requests

response = requests.post(
    "http://localhost:5000/api/chat",
    json={
        "message": "I'm feeling really stressed today",
        "face_image": "<base64_encoded_image>"  # Optional
    }
)

print(response.json())
```

### Response

```json
{
    "success": true,
    "reply": "I can understand feeling frustrated. Your feelings are valid. Would you like to talk about what's bothering you?",
    "emotion_analysis": {
        "text_emotion": "fear",
        "face_emotion": "neutral",
        "combined_emotion": "fear",
        "confidence": 0.75,
        "intensity": "medium"
    },
    "intent": "venting"
}
```

## Modules Description

### 1. User Authentication Module
Handles secure user registration, login, and session management using bcrypt for password hashing.

### 2. Text Emotion Recognition Module
Uses transformer-based models or keyword matching to detect emotions from text input. Supports emotions: happy, sad, angry, fear, surprise, disgust, neutral.

### 3. Facial Emotion Recognition Module
Utilizes OpenCV and FER library to detect faces and classify facial expressions into emotional categories.

### 4. Dialogue Module
Generates empathetic responses based on detected emotions, including acknowledgments, follow-up questions, and coping strategies.

### 5. Speech Module
Provides speech-to-text (using Google Speech Recognition) and text-to-speech (using gTTS or pyttsx3) capabilities.

## Technologies Used

- **Backend**: Flask, Flask-CORS, Flask-SQLAlchemy
- **Frontend**: Streamlit
- **AI/ML**: PyTorch, Transformers, TensorFlow
- **NLP**: Hugging Face Transformers, NLTK
- **Computer Vision**: OpenCV, FER
- **Speech**: SpeechRecognition, gTTS, pyttsx3
- **Database**: SQLite with SQLAlchemy

## Future Improvements

- [ ] Add more sophisticated emotion detection models
- [ ] Implement conversation history persistence
- [ ] Add multi-language support
- [ ] Integrate with professional mental health resources
- [ ] Add more coping strategies and exercises
- [ ] Implement real-time video emotion tracking

## Author

**Choong Yoong Sheng**  
Student ID: 23WMR14528  
Supervisor: Ms. ANUREHKA A/P MAGHESWARAN  
Tunku Abdul Rahman University of Management and Technology

## License

This project is developed for academic purposes as part of Final Year Project (FYP).

## Disclaimer

EmoCare is designed to provide emotional support and is not a substitute for professional mental health services. If you are experiencing a mental health crisis, please contact a qualified mental health professional or emergency services.
