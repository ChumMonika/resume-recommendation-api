"""
Utility functions for resume parsing
"""
import PyPDF2
import docx
import io
from typing import Union


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF file"""
    try:
        pdf_file = io.BytesIO(file_bytes)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to parse PDF: {str(e)}")


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from DOCX file"""
    try:
        doc_file = io.BytesIO(file_bytes)
        doc = docx.Document(doc_file)
        
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to parse DOCX: {str(e)}")


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extract text from TXT file"""
    try:
        return file_bytes.decode('utf-8').strip()
    except Exception as e:
        raise ValueError(f"Failed to parse TXT: {str(e)}")


def parse_resume_file(file_content: bytes, filename: str) -> str:
    """
    Parse resume file based on extension
    
    Args:
        file_content: Raw file bytes
        filename: Original filename with extension
        
    Returns:
        Extracted text content
        
    Raises:
        ValueError: If file format unsupported or parsing fails
    """
    file_ext = filename.lower().split('.')[-1]
    
    if file_ext == 'pdf':
        return extract_text_from_pdf(file_content)
    elif file_ext in ['docx', 'doc']:
        return extract_text_from_docx(file_content)
    elif file_ext == 'txt':
        return extract_text_from_txt(file_content)
    else:
        raise ValueError(f"Unsupported file format: .{file_ext}. Please use PDF, DOCX, or TXT")


def validate_resume_text(text: str, min_length: int = 50) -> bool:
    """
    Validate that resume text is sufficient for processing
    
    Args:
        text: Resume text
        min_length: Minimum required characters
        
    Returns:
        True if valid
        
    Raises:
        ValueError: If validation fails
    """
    if not text or len(text.strip()) < min_length:
        raise ValueError(f"Resume text too short. Minimum {min_length} characters required.")
    
    return True


def clean_resume_text(text: str) -> str:
    """
    Apply light cleaning to extracted resume text.
    
    This performs document similarity matching, not skill extraction.
    We clean basic noise but preserve the full document content for
    comprehensive matching against job descriptions.
    
    Args:
        text: Raw extracted text
        
    Returns:
        Cleaned text ready for TF-IDF processing
    """
    import re
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove email addresses
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '', text)
    
    # Remove phone numbers (various formats)
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '', text)
    text = re.sub(r'\b\(\d{3}\)\s*\d{3}[-.]?\d{4}\b', '', text)
    
    # Remove URLs
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text