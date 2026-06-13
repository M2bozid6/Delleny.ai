@echo off
cd /d %~dp0
if not exist venv (
    py -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt
if not exist .env (
    copy .env.example .env
    echo Created .env from .env.example - please put your OpenAI API key in backend\.env
)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
