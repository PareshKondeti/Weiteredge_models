
---

# How to Run This Project in VS Code (Step-by-Step)

If you download this code and want to run it in Visual Studio Code, follow these steps:

1. **Install Python 3.10 or newer** (if not already installed).
2. **Open the project folder in VS Code.**
3. **Open a terminal in VS Code** (Terminal > New Terminal).
4. **(Optional) Create a virtual environment:**
  - Windows: `python -m venv venv`  
  - Activate: `venv\\Scripts\\activate`
5. **Install the requirements:**
  - `pip install -r requirements.txt`
6. **Set up environment variables:**
  - Create a `.env` file in the root folder (if needed) and add your OpenRouter API key and any other settings (see code comments for details).
7. **Start the backend server:**
  - `uvicorn app.main:app --reload`
8. **Open your browser and go to:**
  - `http://127.0.0.1:8000`
9. **Use the web UI to upload a PDF or enter text, select a model, and click Summarize!**

**Tip:** If you make code changes, the server will auto-reload if you use `--reload`.
# Project Walkthrough: Intelligent Document Summarizer

This file explains the workflow, code structure, and requirements of your project in a beginner-friendly way.

---

## Project Workflow Overview

Your project is an **AI-powered document summarizer**. Here’s how it works step by step:

1. **User uploads a PDF or pastes text** on the web interface.
2. The backend **extracts and cleans the text**.
3. The backend **detects the language** and, if needed, translates it.
4. The backend **summarizes the text** using a selected AI model (like Llama, Gemini, etc.).
5. The backend also **analyzes sentiment, extracts keywords, and finds entities**.

# Document Summarizer: Deep Technical Walkthrough

This document provides a comprehensive, beginner-friendly, in-depth explanation of the document summarizer codebase. It covers the workflow, each file, every function, and the rationale for all requirements. If you are new to coding, this guide will help you understand how all the pieces fit together.

---

## 1. Project Structure & Purpose

```
document-summarizer/
  README.md                # Project overview and instructions
  requirements.txt         # List of all Python libraries needed
  app/
    __init__.py         # Marks 'app' as a Python package
    main.py             # Main backend logic (API endpoints)
    models/
      __init__.py     # Marks 'models' as a package
      analyzer.py     # Text analysis (sentiment, keywords, entities)
      pdf_processor.py # PDF text extraction
      summarizer.py    # Summarization logic (LLM & fallback)
    templates/
      index.html      # Web UI (frontend)
    utils/
      __init__.py     # Marks 'utils' as a package
      language.py     # Language detection
      preprocessing.py # Text cleaning & splitting
  static/
    css/
      styles.css      # Web UI styling
    js/
      app.js         # Frontend logic (API calls, UI updates)
```

---

## 2. Workflow: How Everything Connects

1. **User opens the web page** and either types text or uploads a PDF.
2. **User selects a model** (e.g., OpenRouter LLM) and clicks "Summarize".
3. **Frontend (JavaScript) sends the data** to the backend API (`/summarize`).
4. **Backend receives the request**:
  - If a PDF is uploaded, it extracts the text.
  - Cleans and splits the text.
  - Detects the language.
  - Summarizes the text using the selected model (or fallback if needed).
  - Analyzes the text (sentiment, keywords, entities).
5. **Backend sends the summary and analysis** back to the frontend.
6. **Frontend displays the results** to the user.

---

## 3. File-by-File, Function-by-Function Deep Dive

### A. `requirements.txt` — Why Each Library?

- **fastapi**: Framework for building APIs (backend logic).
- **uvicorn**: Runs the FastAPI app (ASGI server).
- **openai**: Used to call OpenRouter LLMs (API for language models).
- **PyMuPDF, pdfplumber, pypdf**: Libraries for extracting text from PDF files. Multiple libraries are used for robustness (if one fails, try another).
- **nltk, textblob**: Natural Language Processing (NLP) libraries for analyzing text (sentiment, keywords, etc.).
- **jinja2**: For rendering HTML templates (the web UI).
- **python-dotenv**: Loads environment variables (like API keys, token limits) from a `.env` file.

---

### B. `app/main.py` — Backend Orchestration

**Purpose:** This is the main backend file. It defines the API endpoints and coordinates all processing.

#### Key Sections:

1. **App Setup**
  - Creates a FastAPI app instance.
  - Configures CORS (allows the frontend to talk to the backend from the browser).

2. **API Endpoints**
  - `/summarize` (POST): Main endpoint. Receives text or PDF, model selection, and token limit. Calls all processing functions and returns the results.
  - `/models` (GET): Returns a list of available LLM models for the frontend dropdown.

3. **Request Handling**
  - Handles file uploads and text input.
  - If a PDF is uploaded, calls the PDF processor to extract text.
  - Calls the summarizer with the selected model and token limit.
  - Calls the analyzer for sentiment, keywords, and entities.
  - Returns a JSON response with the summary and analysis.

**Why?** This file is the "traffic controller"—it receives requests, decides what needs to be done, and sends back the results.

---

### C. `app/models/summarizer.py` — Summarization Logic

**Purpose:** Handles all summarization, including calling LLMs and providing a fallback if the LLM fails.

#### Main Functions:

1. **summarize_text(text, model, token_limit)**
  - Cleans and splits the text.
  - Truncates the text to fit the token limit.
  - Calls the selected LLM via OpenRouter API.
  - If the LLM call fails, uses extractive summarization (selects key sentences).
  - Returns the summary.

2. **call_openrouter_api(text, model, token_limit)**
  - Sends a request to the OpenRouter API with the selected model and token limit.
  - Handles API errors (e.g., model not found, token limit exceeded).
  - Returns the summary or an error message.

3. **extractive_summary(text)**
  - Selects the most important sentences from the text as a fallback summary (uses simple NLP techniques).

**Why?** This file makes sure you always get a summary, even if the LLM is unavailable or fails.

---

### D. `app/models/pdf_processor.py` — PDF Text Extraction

**Purpose:** Extracts text from PDF files using multiple libraries for reliability.

#### Main Function:

1. **extract_text_from_pdf(file)**
  - Tries to extract text using PyMuPDF.
  - If that fails, tries pdfplumber.
  - If that fails, tries pypdf.
  - Returns the extracted text or an error if all methods fail.

**Why?** PDFs can be tricky; using multiple libraries increases the chance of successful extraction.

---

### E. `app/models/analyzer.py` — Text Analysis

**Purpose:** Analyzes the text for sentiment, keywords, and named entities.

#### Main Function:

1. **analyze_text(text)**
  - Uses NLTK and TextBlob to analyze sentiment (positive/negative/neutral).
  - Extracts keywords (important words/phrases).
  - Identifies named entities (people, places, organizations).
  - Returns the analysis results.

**Why?** Adds extra value to the summary by providing insights about the text.

---

### F. `app/utils/preprocessing.py` — Text Cleaning & Splitting

**Purpose:** Prepares the text for summarization and analysis.

#### Main Functions:

1. **clean_text(text)**
  - Removes unwanted characters, extra spaces, and formatting issues.

2. **split_into_sentences(text)**
  - Splits the text into sentences (for summarization and analysis).

**Why?** Clean, well-structured text improves the quality of summaries and analysis.

---

### G. `app/utils/language.py` — Language Detection

**Purpose:** Detects the language of the input text.

#### Main Function:

1. **detect_language(text)**
  - Uses TextBlob to guess the language (e.g., English, French, etc.).

**Why?** Some models or processing steps may depend on the language.

---

### H. `app/templates/index.html` — Web UI

**Purpose:** The main web page users interact with.

#### Key Elements:

- Text input box and file upload for documents.
- Dropdown to select the LLM model.
- Button to submit for summarization.
- Displays summary and analysis results.

**Why?** Provides a user-friendly interface for interacting with the backend.

---

### I. `static/js/app.js` — Frontend Logic

**Purpose:** Handles all frontend logic and communication with the backend.

#### Main Functions:

- Handles form submission and file uploads.
- Sends requests to the backend API.
- Receives and displays results (summary, analysis) in the UI.

**Why?** Connects the user interface to the backend processing.

---

### J. `static/css/styles.css` — Styling

**Purpose:** Styles the web UI for a clean, modern look.

**Why?** Improves user experience and makes the app visually appealing.

---

## 4. Example: Step-by-Step Workflow

1. User opens the web page and uploads a PDF or enters text.
2. User selects a model and clicks "Summarize".
3. JavaScript sends the data to the backend (`/summarize`).
4. Backend extracts and cleans the text, detects language, summarizes, and analyzes.
5. Backend sends the results back to the frontend.
6. Frontend displays the summary and analysis to the user.

---

## 5. Why Each Requirement Is Used (Summary Table)

| Requirement      | Why It's Needed                                      |
|------------------|------------------------------------------------------|
| fastapi, uvicorn | Build and serve the backend API                      |
| openai           | Call OpenRouter LLMs                                 |
| PyMuPDF, etc.    | Extract text from PDFs (robustness)                  |
| nltk, textblob   | NLP: sentiment, keywords, entities                   |
| jinja2           | Render HTML templates                                |
| python-dotenv    | Load environment variables (API keys, token limits)  |

---

## 6. How to Extend or Modify

- **Add a new model:** Update the model list in the backend and frontend.
- **Change token limit:** Adjust the environment variable or backend logic.
- **Improve analysis:** Enhance `analyzer.py` with more NLP features.
- **Change UI:** Edit `index.html`, `app.js`, or `styles.css`.

---

## 7. Summary

This codebase is designed to be robust, flexible, and beginner-friendly. It combines modern web technologies, powerful language models, and classic NLP to provide document summarization and analysis with a simple web interface. Every part is modular, so you can easily extend or modify it as you learn more about coding and NLP.
