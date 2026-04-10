@echo off
REM 使用默认 Python 环境（支持 torch + YOLO + 百度 AI）
echo Starting AI Construction Site Check-in API...
echo Python: D:\python\python.exe

D:\python\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

pause