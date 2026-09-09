import pymupdf


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract text from a PDF resume."""

    document = pymupdf.open(pdf_path)

    text = ""

    for page in document:
        text += page.get_text()

    document.close()

    if not text.strip():
        raise ValueError("No text could be extracted from the PDF.")

    return text