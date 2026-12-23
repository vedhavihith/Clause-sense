import io
import os
import shutil

import fitz
from docx import Document
from pathlib import Path


def extract_pdf_text(file_path: str) -> str:
    text = []
    try:
        doc = fitz.open(file_path)
        
        if doc.is_encrypted:
            # Try opening with empty password
            if not doc.authenticate(""):
                doc.close()
                raise ValueError("The uploaded PDF is password-protected and cannot be read.")

        for page_number, page in enumerate(doc, start=1):
            try:
                page_text = page.get_text("text")
                if not (page_text and page_text.strip()):
                    # Scanned page: render it and read it with OCR
                    try:
                        png = page.get_pixmap(dpi=200).tobytes("png")
                        page_text = ocr_image(io.BytesIO(png))
                    except Exception:
                        page_text = ""
                if page_text and page_text.strip():
                    text.append(f"\n[PAGE {page_number}]\n{page_text}")
            except Exception:
                continue

        doc.close()
    except Exception as e:
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")

    full_text = "\n".join(text).strip()
    if not full_text:
        raise ValueError("The uploaded PDF contains no extractable text (if it is scanned, install Tesseract OCR).")

    return full_text


def extract_docx_text(file_path: str) -> str:
    try:
        doc = Document(file_path)
        paragraphs = []

        # 1. Paragraph text
        for p in doc.paragraphs:
            if p.text and p.text.strip():
                paragraphs.append(p.text.strip())

        # 2. Table text (contracts often put key clauses/fees in tables)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    paragraphs.append(" | ".join(row_text))

        full_text = "\n".join(paragraphs).strip()
        if not full_text:
            raise ValueError("The uploaded DOCX contains no extractable text.")

        return full_text
    except Exception as e:
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")


def ocr_image(source) -> str:
    import pytesseract
    from PIL import Image

    windows_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if not shutil.which("tesseract") and os.path.exists(windows_path):
        pytesseract.pytesseract.tesseract_cmd = windows_path
    with Image.open(source) as image:
        return pytesseract.image_to_string(image)


def extract_other_text(file_path: str, extension: str) -> str:
    try:
        if extension in IMAGE_EXTENSIONS:
            return ocr_image(file_path)
        if extension == ".odt":
            from odf import teletype
            from odf.opendocument import load
            parts = []

            def walk(node):
                if getattr(node, "qname", ("", ""))[1] in ("p", "h"):
                    parts.append(teletype.extractText(node))
                else:
                    for child in node.childNodes:
                        walk(child)

            walk(load(file_path).text)
            return "\n".join(parts)

        raw = Path(file_path).read_text(encoding="utf-8", errors="ignore")
        if extension == ".rtf":
            from striprtf.striprtf import rtf_to_text
            return rtf_to_text(raw)

        from bs4 import BeautifulSoup
        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        for tag in soup(["p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4"]):
            tag.append("\n")
        return soup.get_text()
    except Exception as e:
        raise ValueError(f"Failed to read {extension} file: {str(e)}")


IMAGE_EXTENSIONS = [".png", ".jpg", ".jpeg", ".tif", ".tiff"]
OTHER_EXTENSIONS = IMAGE_EXTENSIONS + [".rtf", ".odt", ".html", ".htm"]


def extract_text(file_path: str) -> str:
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)
    elif extension == ".docx":
        return extract_docx_text(file_path)
    elif extension in [".txt", ".md"]:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception as e:
            raise ValueError(f"Failed to read text file: {str(e)}")
    elif extension in OTHER_EXTENSIONS:
        return extract_other_text(file_path, extension)
    else:
        raise ValueError(f"Unsupported file type '{extension}'.")
