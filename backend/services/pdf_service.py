import pymupdf as fitz
import os
import uuid

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


def process_pdf(file):
    document_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{document_id}.pdf")

    with open(file_path, "wb") as f:
        f.write(file)

    pdf = fitz.open(file_path)

    pages = []

    for page_number, page in enumerate(pdf, start=1):
        text = page.get_text("text").strip()

        if text:
            pages.append({
                "page": page_number,
                "text": text
            })

    pdf.close()

    return {
        "document_id": document_id,
        "filename": os.path.basename(file_path),
        "total_pages": len(pages),
        "pages": pages
    }
