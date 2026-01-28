@echo off
echo ================================================
echo EmoCare - 依賴套件安裝腳本
echo ================================================
echo.

echo [Step 1/4] 升級 pip...
python -m pip install --upgrade pip
echo.

echo [Step 2/4] 安裝核心套件...
pip install flask flask-cors flask-sqlalchemy flask-login streamlit requests bcrypt python-dotenv SQLAlchemy
echo.

echo [Step 3/4] 安裝電腦視覺和 NLP 套件...
pip install opencv-python numpy Pillow nltk
echo.

echo [Step 4/4] 安裝語音套件 (TTS)...
pip install gTTS SpeechRecognition
echo.

echo ================================================
echo 基本安裝完成！
echo ================================================
echo.
echo 可選套件 (需要更多時間和空間):
echo   - 深度學習情緒識別: pip install tensorflow fer
echo   - Transformer NLP:   pip install torch transformers
echo.
echo 啟動方式:
echo   1. 運行 run_backend.bat (啟動後端)
echo   2. 運行 run_frontend.bat (啟動前端)
echo ================================================
pause
