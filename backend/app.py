"""
PoliGen FastAPI application.
All routes are thin controllers — business logic lives in services/.

Start with:
    cd d:\\pg\\backend
    d:\\pg\\.venv\\Scripts\\uvicorn app:app --reload --host 0.0.0.0 --port 8000
"""
import os
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from config import ANTHROPIC_API_KEY, MODEL_NAME
from models.schemas import AnswerResponse, HealthResponse, SessionResponse, StatusResponse
from services.audio import text_to_audio
from services.document import extract_text
from services.llm import summarize
from services.pdf_gen import summary_to_pdf
from services.rag import answer_question, build_vectordb
from utils.session import session_store

app = FastAPI(title="PoliGen API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", api_key_set=bool(ANTHROPIC_API_KEY), model=MODEL_NAME)


@app.post("/upload/", response_model=SessionResponse)
async def upload_file(file: UploadFile = File(...), language: str = Form("en")):
    raw  = await file.read()
    text = extract_text(raw, file.filename or "upload.txt")
    sid  = str(uuid.uuid4())
    session_store.create(sid, {
        "text": text, "language": language,
        "summary":  summarize(text, language),
        "vectordb": build_vectordb(text),
    })
    return SessionResponse(session_id=sid, summary=session_store.get(sid)["summary"])


@app.post("/summarize-text/", response_model=SessionResponse)
def summarize_text(text: str = Form(...), language: str = Form("en")):
    if not text.strip():
        raise HTTPException(status_code=400, detail="No text provided.")
    t   = text.strip()
    sid = str(uuid.uuid4())
    session_store.create(sid, {
        "text": t, "language": language,
        "summary":  summarize(t, language),
        "vectordb": build_vectordb(t),
    })
    return SessionResponse(session_id=sid, summary=session_store.get(sid)["summary"])


@app.post("/audio/")
def get_audio(session_id: str = Form(...), language: str = Form("en")):
    data = session_store.get(session_id)
    if not data:
        raise HTTPException(status_code=404, detail="Session not found.")
    old = data.get("audio_path")
    if old and os.path.exists(old):
        os.remove(old)
    path = text_to_audio(data["summary"], language)
    session_store.update(session_id, "audio_path", path)
    return FileResponse(path, media_type="audio/mpeg", filename="summary.mp3")


@app.post("/pdf/")
def get_pdf(session_id: str = Form(...)):
    data = session_store.get(session_id)
    if not data:
        raise HTTPException(status_code=404, detail="Session not found.")
    old = data.get("pdf_path")
    if old and os.path.exists(old):
        os.remove(old)
    path = summary_to_pdf(data["summary"])
    session_store.update(session_id, "pdf_path", path)
    return FileResponse(path, media_type="application/pdf", filename="summary.pdf")


@app.post("/ask/", response_model=AnswerResponse)
def ask(session_id: str = Form(...), question: str = Form(...)):
    data = session_store.get(session_id)
    if not data:
        raise HTTPException(status_code=404, detail="Session not found.")
    vdb = data.get("vectordb")
    if not vdb:
        raise HTTPException(status_code=500, detail="RAG index missing for this session.")
    return AnswerResponse(answer=answer_question(vdb, question))


@app.post("/cleanup/", response_model=StatusResponse)
def cleanup(session_id: str = Form(...)):
    session_store.delete(session_id)
    return StatusResponse(status="cleaned")
