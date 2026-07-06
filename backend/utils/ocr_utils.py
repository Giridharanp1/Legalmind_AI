import os
import fitz  # PyMuPDF
from PIL import Image
import io
import pytesseract
from backend.config.settings import TESSERACT_CMD

# Attempt to configure Tesseract path
if os.path.exists(TESSERACT_CMD):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
else:
    # If not found at specific path, try to let pytesseract find it in system path
    pass

def clean_extracted_text(text: str) -> str:
    """
    Cleans up whitespace and formatting characters from OCR text.
    """
    if not text:
        return ""
    # Standardize newlines
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    # Remove multiple spaces/newlines
    lines = [line.strip() for line in cleaned.split("\n")]
    return "\n".join([line for line in lines if line])

def ocr_image(image_bytes: bytes) -> str:
    """
    Performs OCR on raw image bytes.
    """
    try:
        image = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(image)
        return clean_extracted_text(text)
    except Exception as e:
        print(f"[OCR Warning] Failed to run Tesseract on image: {e}")
        return ""

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts text page by page. If a page has little/no text, it converts 
    the page to an image and runs OCR via Tesseract.
    """
    doc = fitz.open(pdf_path)
    full_text = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        
        # If selectable text is insufficient, perform OCR
        if len(text.strip()) < 50:
            print(f"[OCR] Page {page_num + 1} seems scanned. Running OCR...")
            try:
                pix = page.get_pixmap(dpi=150)
                img_data = pix.tobytes("png")
                ocr_text = ocr_image(img_data)
                full_text.append(ocr_text)
            except Exception as e:
                print(f"[OCR Error] Failed to OCR page {page_num + 1}: {e}")
                full_text.append(text)  # fallback to whatever text PyMuPDF found
        else:
            full_text.append(text)

    return clean_extracted_text("\n".join(full_text))

def extract_text(file_path: str) -> str:
    """
    Determines file type and extracts text accordingly.
    """
    _, ext = os.path.splitext(file_path.lower())
    
    if ext == ".pdf":
        return extract_text_from_pdf(file_path)
    elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
        with open(file_path, "rb") as f:
            return ocr_image(f.read())
    else:
        # Fallback raw reading
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return clean_extracted_text(f.read())
        except Exception as e:
            raise ValueError(f"Unsupported file format: {ext}. Error: {e}")
