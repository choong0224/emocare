@echo off
echo ================================================
echo EmoCare - Starting Frontend (Streamlit)
echo ================================================
cd "c:\FYP ##\frontend"

REM 使用 python -m 來運行 streamlit (解決 PATH 問題)
python -m streamlit run app.py
pause
