# PoliGen

RAG-powered legal/policy document summarizer.
Upload a PDF/DOCX/TXT → get a summary in English, Hindi, or Kannada → ask questions → download PDF/audio.

---

## Project layout

```
d:\pg\
├── .env                  ← API keys (never commit this)
├── .venv\                ← Python 3.11 virtual environment
├── backend\
│   ├── app.py            ← FastAPI routes
│   ├── config.py         ← All settings (reads .env)
│   ├── models\schemas.py ← Pydantic response models
│   ├── services\
│   │   ├── document.py   ← PDF/DOCX/TXT text extraction
│   │   ├── llm.py        ← Claude summarization
│   │   ├── rag.py        ← ChromaDB vector search + Q&A
│   │   ├── audio.py      ← Google TTS (gTTS)
│   │   └── pdf_gen.py    ← ReportLab PDF generation
│   └── utils\session.py  ← In-memory session store
└── frontend\
    └── index.html        ← Single-file UI (open directly in browser)
```

---

## First-time setup

> Only needed once. Skip to **"Start the app"** on subsequent runs.

### 1. Prerequisites
- Python **3.11** installed (`py -3.11 --version` should print `3.11.x`)
- Internet connection (to download the 80 MB embedding model on first run)

### 2. Create the venv (Python 3.11)
```powershell
py -3.11 -m venv d:\pg\.venv
```

### 3. Install packages
```powershell
d:\pg\.venv\Scripts\pip.exe install fastapi "uvicorn[standard]" python-multipart langchain langchain-core langchain-anthropic langchain-text-splitters langchain-community langchain-huggingface anthropic pypdf2 python-docx python-dotenv reportlab gtts sentence-transformers chromadb
```

### 4. Add your API key
Edit `d:\pg\.env`:
```
ANTHROPIC_API_KEY=sk-ant-...your-key-here...
MODEL_NAME=claude-3-haiku-20240307
```

---

## ▶ Start the app

Run this **every time** you want to start the server:

```powershell
Start-Process -FilePath "d:\pg\.venv\Scripts\uvicorn.exe" `
  -ArgumentList "app:app", "--app-dir", "d:\pg\backend", "--host", "0.0.0.0", "--port", "8001" `
  -NoNewWindow -PassThru
```

Then open the UI — just double-click or paste in browser:
```
d:\pg\frontend\index.html
```

Health check (confirm server is running):
```powershell
curl http://localhost:8001/health
```
Expected: `{"status":"ok","api_key_set":true,"model":"claude-3-haiku-20240307"}`

---

## Stop the server

```powershell
Get-Process uvicorn | Stop-Process -Force
```

---

## Notes

| Thing | Detail |
|---|---|
| Python version | Must be **3.11** — Python 3.14 breaks uvicorn on Windows |
| Embeddings | Local `sentence-transformers/all-MiniLM-L6-v2` (80 MB, cached after first download) |
| Anthropic/Claude | Text generation only — has no embeddings API, local embeddings is correct |
| Port | `8001` (8000 had a ghost socket issue on this machine) |
| First startup | ~15 seconds (loads the embedding model into memory) |
| Subsequent startups | ~3–5 seconds |
