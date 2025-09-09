
# How to Run This Project in VS Code

If you have downloaded this code and want to run it locally in Visual Studio Code, follow these steps:

1. **Install Python 3.10 or newer** (from https://www.python.org/downloads/).
2. **Open the project folder in VS Code.**
3. **Open a terminal in VS Code** (Terminal > New Terminal).
4. **(Optional) Create a virtual environment:**
   - Windows: `python -m venv venv`  
   - Activate: `venv\\Scripts\\activate`
5. **Install dependencies:**
   - `pip install -r requirements.txt`
6. **Set up environment variables (required):**
   - At minimum set `OPENROUTER_API_KEY`.
   - Windows PowerShell (temporary for this terminal):
     ```powershell
     $env:OPENROUTER_API_KEY="<your-openrouter-key>"
     ```
   - Or create a `.env` file and run with `--env-file .env`.
7. **Start the backend server:**
   - `uvicorn app.main:app --reload`
8. **Open your browser and go to:**
   - `http://127.0.0.1:8000`
9. **Use the web UI to upload a PDF or enter text, select a model, and click Summarize!**

**Tip:** If you make code changes, the server will auto-reload if you use `--reload`.

# Intelligent Document Summarizer

An AI-powered web application that lets you upload PDF files or paste text, and instantly get concise, easy-to-read summaries, key points, keywords, and sentiment. Built with FastAPI, Google Gemini API, NLTK, TextBlob, PyMuPDF, and more.

---

## Features
- **Upload PDF files** (up to 10MB) or paste text (up to 50,000 characters)
- **Abstractive summarization** using Google Gemini API (state-of-the-art LLM)
- **Extractive summarization** fallback (TextRank-like)
- **Configurable summary length:** short / medium / long
- **Language detection:** English, Hindi, Tamil (auto-detects and translates if needed)
- **Sentiment analysis** (VADER), **keyword extraction** (TextBlob), simple entity recognition
- **Responsive web UI** with drag-and-drop, progress, and error handling

---

## How It Works
1. **Upload** a PDF or paste your text into the web app.
2. The app extracts and cleans the text.
3. The text is sent to the Gemini API with a guiding prompt for summarization.
4. The AI returns a summary, key points, keywords, and sentiment.
5. You see the results instantly in your browser.

---

## Quickstart (Local)
1. **Install Python 3.11 or newer**
2. **Install requirements:**
   ```
   pip install -r requirements.txt
   ```
3. **Run the server (with env var set):**
   ```
   uvicorn app.main:app --reload
   ```
4. **Open your browser:**
   - [http://localhost:8000](http://localhost:8000) (Web UI)
   - [http://localhost:8000/docs](http://localhost:8000/docs) (API docs)

---

## Environment Variables

- `OPENROUTER_API_KEY` (required): Your OpenRouter API key used by the abstractive summarizer.
- `OPENROUTER_MAX_TOKENS` (optional, default 3500): Max output tokens for summaries.
- `MAX_FILE_SIZE` (optional, default 10485760): Max upload size in bytes.
- `SUPPORTED_LANGUAGES` (optional, default `en,hi,ta,bn`): Comma-separated list.

Example `.env` content:
```
OPENROUTER_API_KEY=sk-or-...
MAX_FILE_SIZE=10485760
SUPPORTED_LANGUAGES=en,hi,ta,bn
OPENROUTER_MAX_TOKENS=1500
```

## Deployment

- Works on any cloud (Render, Azure, AWS, etc.). For a free option, Render is straightforward.
- Render configuration:
  - Build command: `pip install -r requirements.txt`
  - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - Environment variables: set `OPENROUTER_API_KEY`, and optionally `MAX_FILE_SIZE`, `SUPPORTED_LANGUAGES`, `OPENROUTER_MAX_TOKENS`.
  - After deploy, open the service URL. UI at `/`, API docs at `/docs`.

---

## Main Files
- `app/main.py`: FastAPI server and API endpoints
- `app/models/summarizer.py`: Summarization logic (Gemini API and extractive)
- `app/models/pdf_processor.py`: PDF text extraction
- `app/models/analyzer.py`: Sentiment, keywords, entities, topic
- `app/utils/`: Text cleaning, language detection

---

## Security Note
- API keys should be provided via environment variables. **Never commit secrets to the repository.**

---

## FAQ
**Q: Why Gemini API?**
A: Gemini is a powerful, cloud-based LLM that gives high-quality summaries for all kinds of documents, without needing a GPU or big server.

**Q: What if Gemini API fails?**
A: The app falls back to extractive summarization, so you always get a summary.

**Q: What about Hugging Face, spaCy, or other models?**
A: This version uses Gemini for abstractive summaries and lightweight, fast libraries for everything else. No Hugging Face or spaCy required.

---

This project makes summarizing and understanding long documents easy for everyone!


