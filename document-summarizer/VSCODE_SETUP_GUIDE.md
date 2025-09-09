# Document Summarizer - VS Code Setup Guide

This guide will help you run the Document Summarizer application in Visual Studio Code without any AI assistance.

## Prerequisites

- **Python 3.10 or newer** installed on your system
- **Visual Studio Code** installed
- **Internet connection** (for downloading dependencies and API calls)

## Step-by-Step Setup

### 1. Open the Project in VS Code

1. Open **Visual Studio Code**
2. Click **File** → **Open Folder**
3. Navigate to and select the `document-summarizer` folder
4. Click **Select Folder**

### 2. Open Terminal in VS Code

1. Click **Terminal** in the top menu
2. Select **New Terminal** (or press `Ctrl + Shift + `` ` ``)
3. The terminal will open at the bottom of VS Code
4. **Important:** Use the integrated VS Code terminal, NOT external PowerShell/Command Prompt

### 3. Create and Activate Virtual Environment

**Run these commands in the VS Code integrated terminal:**

**For Windows:**
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1
```

**For Mac/Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

**Note:** 
- You should see `(venv)` at the beginning of your terminal prompt when activated
- The VS Code terminal automatically opens in the correct directory (`document-summarizer`)
- **DO NOT** use external PowerShell/Command Prompt - use only the integrated VS Code terminal

### 4. Install Required Dependencies

**Run these commands in the VS Code integrated terminal:**

```powershell
# Install all required packages
pip install -r requirements.txt
```

**If you get network timeout errors, install packages one by one:**
```powershell
pip install fastapi uvicorn
pip install openai
pip install pdfplumber pymupdf pypdf
pip install nltk textblob pandas numpy requests
pip install python-multipart jinja2
```

**Important:** Always run these commands in the VS Code terminal, not external PowerShell!

### 5. Download NLTK Data

**Run this command in the VS Code integrated terminal:**

```powershell
python -c "import nltk; nltk.download('punkt_tab'); nltk.download('punkt'); nltk.download('stopwords'); nltk.download('vader_lexicon')"
```

### 6. Start the Server

**Run this command in the VS Code integrated terminal:**

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Expected Output:**
```
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### 7. Access the Application

1. Open your web browser
2. Go to `http://127.0.0.1:8000`
3. You should see the Document Summarizer web interface

## Troubleshooting

### Common Issues and Solutions

#### Issue 1: "ModuleNotFoundError: No module named 'app'"
**Solution:** 
- Make sure you're using the **VS Code integrated terminal**, not external PowerShell
- The VS Code terminal automatically opens in the correct directory (`document-summarizer`)
- If you accidentally used external PowerShell, close it and use the VS Code terminal instead

#### Issue 2: "Resource punkt_tab not found"
**Solution:** Run the NLTK download command again:
```powershell
python -c "import nltk; nltk.download('punkt_tab')"
```

#### Issue 3: "Unable to connect to the remote server"
**Solution:** 
- Check if the server is running (look for the INFO messages)
- Make sure you're using `http://127.0.0.1:8000` (not `localhost`)
- Try stopping the server (`Ctrl+C`) and restarting it

#### Issue 4: "pip install" fails with timeout
**Solution:** Install packages one by one or use a different network:
```powershell
pip install --timeout 1000 package_name
```

#### Issue 5: Virtual environment not activating
**Solution:** 
- Make sure you're in the correct directory
- Try the full path: `.\venv\Scripts\Activate.ps1`
- For PowerShell execution policy issues, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

## Project Structure

```
document-summarizer/
├── app/
│   ├── main.py              # Main FastAPI application
│   ├── models/              # PDF processing, summarization, analysis
│   ├── templates/           # HTML templates
│   └── utils/               # Helper functions
├── static/                  # CSS and JavaScript files
├── venv/                    # Virtual environment (created by you)
├── requirements.txt         # Python dependencies
└── VSCODE_SETUP_GUIDE.md   # This guide
```

## How to Use the Application

1. **Upload a PDF** or **paste text** in the text area
2. **Select a model** from the dropdown (e.g., GPT-4o)
3. **Choose summary length** (short, medium, long)
4. **Click "Summarize"**
5. **View results** including summary, sentiment analysis, keywords, and entities

## API Endpoints

- **Web Interface:** `http://127.0.0.1:8000`
- **API Documentation:** `http://127.0.0.1:8000/docs`
- **Health Check:** `http://127.0.0.1:8000/api/health`

## Stopping the Server

- Press `Ctrl+C` in the terminal to stop the server
- Or close the terminal window

## Restarting the Application

1. **Open terminal in VS Code** (Terminal → New Terminal)
2. **The terminal automatically opens in the correct directory** (`document-summarizer`)
3. **Activate virtual environment:** `.\venv\Scripts\Activate.ps1`
4. **Start server:** `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`

**Note:** No need to navigate directories - VS Code terminal opens in the project folder automatically!

## Environment Variables (Optional)

Create a `.env` file in the project root for API keys:
```
OPENROUTER_API_KEY=your_api_key_here
MAX_FILE_SIZE=10485760
```

## Features

- **PDF Text Extraction** using multiple libraries for reliability
- **AI-Powered Summarization** via OpenRouter API
- **Text Analysis** including sentiment, keywords, and entities
- **Multiple Language Support** (English, Hindi, Tamil, Bengali)
- **Web Interface** with modern UI
- **REST API** for programmatic access

## Need Help?

If you encounter issues not covered in this guide:
1. **Check the terminal output for error messages** (in VS Code terminal)
2. **Verify all dependencies are installed:** `pip list`
3. **Ensure you're using the VS Code integrated terminal** (not external PowerShell)
4. **Try restarting VS Code and the terminal**
5. **Check the API documentation at** `http://127.0.0.1:8000/docs`

**Remember:** Always use the VS Code integrated terminal for the best experience!

---

**Happy Summarizing!** 🚀
