from PyPDF2 import PdfReader
from docx import Document
import io 

def extract_resume_text(file):
    file_name = file.name.lower()
    if file_name.endswith(".pdf"):
        pdf = PdfReader(io.BytesIO(file.getvalue()))
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
        return text

    elif file_name.endswith(".docx"):
        doc = Document(io.BytesIO(file.getvalue()))
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text 
    else:
        return "Unsupported File formate"
