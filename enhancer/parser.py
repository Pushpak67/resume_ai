import PyPDF2
from docx import Document


def extract_pdf_text(file):
    reader = PyPDF2.PdfReader(file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


def extract_docx_text(file):
    doc = Document(file)
    text = ""

    for para in doc.paragraphs:
        text += para.text + "\n"

    return text


def extract_resume_text(file):
    filename = file.name.lower()

    if filename.endswith('.pdf'):
        return extract_pdf_text(file)

    elif filename.endswith('.docx'):
        return extract_docx_text(file)

    return ""

def extract_resume_text(file):
    try:
        return file.read().decode('utf-8')
    except:
        return "Could not extract text"