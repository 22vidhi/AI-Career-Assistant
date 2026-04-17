import pdfplumber
import docx
import os
import spacy
import re

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
  
    nlp = None

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(docx_path):
    doc = docx.Document(docx_path)
    text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    return text

def parse_resume(file_path):
    if file_path.endswith('.pdf'):
        text = extract_text_from_pdf(file_path)
    elif file_path.endswith('.docx'):
        text = extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format. Only PDF and DOCX are supported.")
    
    return clean_text(text)

def clean_text(text):
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_skills(text, common_skills):
   
    skills_found = []
    text_lower = text.lower()
    for skill in common_skills:
        if re.search(r'\b' + re.escape(skill.lower()) + r'\b', text_lower):
            skills_found.append(skill)
    return list(set(skills_found))
