import os
import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image
import io
from .cleaning import cleaner

def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    try:
        # Try PyMuPDF first for speed and basic text extraction
        doc = fitz.open(file_path)
        for page in doc:
            page_text = page.get_text()
            if not page_text.strip():
                # If page is empty, it might be a scanned image. Use OCR.
                pix = page.get_pixmap()
                img = Image.open(io.BytesIO(pix.tobytes()))
                # Assumes marathi language pack (mar) is installed for Tesseract
                page_text = pytesseract.image_to_string(img, lang='mar')
            text += page_text + "\n"
    except Exception as e:
        print(f"PyMuPDF failed, falling back to pdfplumber: {e}")
        # Fallback to pdfplumber
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                
    return cleaner.clean_text(text)

def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8') as f:
            return cleaner.clean_text(f.read())
    else:
        raise ValueError(f"Unsupported file format: {ext}")
