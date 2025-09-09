import io
import time
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import MAX_FILE_SIZE, SUPPORTED_LANGUAGES
from .models.pdf_processor import PDFProcessor
from .models.summarizer import Summarizer
from .models.analyzer import Analyzer
from .utils.preprocessing import clamp_text_length
from .utils.language import detect_language_heuristic


app = FastAPI(title="Intelligent Document Summarizer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")

pdf_processor = PDFProcessor(max_file_size_bytes=MAX_FILE_SIZE)
summarizer = Summarizer()
analyzer = Analyzer()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/health")
async def health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "models": summarizer.health_status(),
        "analysis": analyzer.health_status(),
        "limits": {"max_file_size": MAX_FILE_SIZE, "supported_languages": SUPPORTED_LANGUAGES},
    }


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)) -> Dict[str, Any]:
    start_time = time.time()
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    contents = await file.read()
    try:
        text, meta = pdf_processor.extract_text_from_pdf_bytes(contents)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {exc}")

    processing_time = round(time.time() - start_time, 3)
    return {
        "text": clamp_text_length(text),
        "metadata": {"file_name": file.filename, **meta, "processing_time": processing_time},
    }


@app.post("/api/analyze")
async def analyze(
    text: str = Form(...),
) -> Dict[str, Any]:
    if not text or len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Empty text")

    text = clamp_text_length(text)
    language = detect_language_heuristic(text)
    entities = analyzer.extract_entities(text)
    sentiment = analyzer.analyze_sentiment(text)
    keywords = analyzer.extract_keywords(text)
    topic = analyzer.classify_topic(text)

    return {
        "language": language,
        "sentiment": sentiment,
        "keywords": keywords,
        "entities": entities,
        "topic": topic,
    }


@app.post("/api/summarize")
async def summarize(
    text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    summary_length: str = Form("medium"),
    language: str = Form("auto"),
    format: str = Form("bullets"),
    include_keywords: bool = Form(True),
    include_sentiment: bool = Form(True),
    model: str = Form("google/gemini-2.5-pro-exp-03-25"),
) -> Dict[str, Any]:
    start_time = time.time()

    if file is not None and file.filename:
        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported")
        contents = await file.read()
        text, _ = pdf_processor.extract_text_from_pdf_bytes(contents)

    if text is None or len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="No input text provided")

    text = clamp_text_length(text)

    detected_lang = detect_language_heuristic(text) if language == "auto" else language
    try:
        prepared_text, prep_meta = summarizer.prepare_text_for_summarization(text, detected_lang)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Preparation failed: {exc}")

    try:
        extractive = summarizer.extractive_summary(prepared_text, length=summary_length)
        abstractive = summarizer.abstractive_summary(prepared_text, length=summary_length, model=model)
        key_points = summarizer.to_key_points(extractive if format == "bullets" else abstractive)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {exc}")

    analysis: Dict[str, Any] = {}
    if include_sentiment:
        analysis["sentiment"] = analyzer.analyze_sentiment(prepared_text)
    if include_keywords:
        analysis["keywords"] = analyzer.extract_keywords(prepared_text)
    analysis["entities"] = analyzer.extract_entities(prepared_text)

    total_time = round(time.time() - start_time, 3)
    meta = {
        "original_length": len(text),
        "summary_length": len(abstractive) if isinstance(abstractive, str) else sum(len(s) for s in abstractive),
        "compression_ratio": round(100 * (1 - (len(abstractive) / max(len(text), 1))), 2) if isinstance(abstractive, str) else None,
        "processing_time": total_time,
        "language_detected": detected_lang,
        **prep_meta,
    }

    return {
        "summary": {
            "extractive": extractive,
            "abstractive": abstractive if isinstance(abstractive, str) else " ".join(abstractive),
            "key_points": key_points,
        },
        "metadata": meta,
        "analysis": analysis,
    }


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": str(exc)})


