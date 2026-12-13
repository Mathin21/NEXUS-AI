import os
import pymupdf

from docx import Document

UPLOAD_DIR = "data/uploads"

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


async def save_file(file):

    path = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    with open(path, "wb") as f:
        f.write(await file.read())

    return path


def extract_pdf(path):

    doc = pymupdf.open(path)

    text = ""

    for page in doc:
        text += page.get_text()

    return text


def extract_docx(path):

    doc = Document(path)

    return "\n".join(
        para.text
        for para in doc.paragraphs
    )


def extract_text(path):

    if path.endswith(".pdf"):
        return extract_pdf(path)

    if path.endswith(".docx"):
        return extract_docx(path)

    if path.endswith(".txt"):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    return ""