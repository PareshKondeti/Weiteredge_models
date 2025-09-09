from __future__ import annotations

from typing import Tuple, Dict, Any
import io

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover
    fitz = None
import pdfplumber
from pypdf import PdfReader


class PDFProcessor:
    def __init__(self, max_file_size_bytes: int):
        self.max_file_size_bytes = max_file_size_bytes

    def extract_text_from_pdf_bytes(self, data: bytes) -> Tuple[str, Dict[str, Any]]:
        if len(data) > self.max_file_size_bytes:
            raise ValueError("File size exceeds limit")
        # Try PyMuPDF first
        if fitz is not None:
            try:
                text_parts = []
                with fitz.open(stream=data, filetype="pdf") as doc:
                    for page in doc:
                        text_parts.append(page.get_text("text"))
                    meta = {
                        "pages": doc.page_count,
                        "is_encrypted": doc.is_encrypted,
                        "engine": "pymupdf",
                    }
                text = "\n".join(text_parts)
                if text.strip():
                    return text, meta
            except Exception:
                pass

        # Fallback: pdfplumber
        try:
            text_parts = []
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                for page in pdf.pages:
                    text_parts.append(page.extract_text() or "")
                meta = {"pages": len(pdf.pages), "is_encrypted": False, "engine": "pdfplumber"}
            text = "\n".join(text_parts)
            if text.strip():
                return text, meta
        except Exception:
            pass

        # Fallback: pypdf
        try:
            reader = PdfReader(io.BytesIO(data))
            text_parts = []
            for page in reader.pages:
                text_parts.append(page.extract_text() or "")
            meta = {"pages": len(reader.pages), "is_encrypted": reader.is_encrypted, "engine": "pypdf"}
            text = "\n".join(text_parts)
            if text.strip():
                return text, meta
        except Exception:
            pass

        raise ValueError("Unable to extract text from PDF. Unsupported or scanned PDF.")


