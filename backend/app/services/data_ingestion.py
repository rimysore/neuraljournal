"""
Data ingestion service for extracting text from various file formats.
"""
import logging
from pathlib import Path
from typing import Optional
import aiofiles

logger = logging.getLogger(__name__)


async def extract_text(file_path: str, file_ext: str) -> str:
    """
    Extract text from a file based on its extension.
    
    Args:
        file_path: Path to the file
        file_ext: File extension (.pdf, .txt, .md, .docx)
        
    Returns:
        Extracted text content
    """
    try:
        if file_ext == '.txt' or file_ext == '.md':
            return await extract_text_file(file_path)
        elif file_ext == '.pdf':
            return await extract_pdf(file_path)
        elif file_ext == '.docx':
            return await extract_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    except Exception as e:
        logger.error(f"Error extracting text from {file_path}: {e}")
        raise


async def extract_text_file(file_path: str) -> str:
    """Extract text from .txt or .md files."""
    try:
        async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
            text = await f.read()
        logger.info(f"Extracted {len(text)} characters from text file")
        return text
    except UnicodeDecodeError:
        # Try with different encoding
        async with aiofiles.open(file_path, 'r', encoding='latin-1') as f:
            text = await f.read()
        return text


async def extract_pdf(file_path: str) -> str:
    """Extract text from PDF files."""
    try:
        from pypdf import PdfReader
        
        reader = PdfReader(file_path)
        text_parts = []
        
        for page_num, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        full_text = "\n\n".join(text_parts)
        logger.info(f"Extracted {len(full_text)} characters from PDF ({len(reader.pages)} pages)")
        
        return full_text
    
    except Exception as e:
        logger.error(f"Error extracting PDF: {e}")
        raise


async def extract_docx(file_path: str) -> str:
    """Extract text from DOCX files."""
    try:
        from docx import Document
        
        doc = Document(file_path)
        text_parts = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        full_text = "\n\n".join(text_parts)
        logger.info(f"Extracted {len(full_text)} characters from DOCX")
        
        return full_text
    
    except Exception as e:
        logger.error(f"Error extracting DOCX: {e}")
        raise


async def extract_email_content(email_data: dict) -> str:
    """
    Extract and format email content.
    
    Args:
        email_data: Email data from Gmail API
        
    Returns:
        Formatted email text
    """
    try:
        subject = email_data.get('subject', 'No Subject')
        sender = email_data.get('from', 'Unknown')
        date = email_data.get('date', '')
        body = email_data.get('body', '')
        
        formatted = f"""
Subject: {subject}
From: {sender}
Date: {date}

{body}
"""
        return formatted.strip()
    
    except Exception as e:
        logger.error(f"Error formatting email: {e}")
        return ""
