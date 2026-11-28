# Task Manager API — лабораторная 1

Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Swagger: http://127.0.0.1:8000/docs

Данные хранятся в памяти одного процесса и исчезают при перезапуске.
