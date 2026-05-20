import io
import streamlit as st


def parse_resume(uploaded_file) -> str:
    """Parse resume from uploaded file. Supports PDF, TXT, DOCX."""
    file_type = uploaded_file.type
    file_name = uploaded_file.name.lower()

    if file_type == "text/plain" or file_name.endswith(".txt"):
        return _parse_txt(uploaded_file)
    elif file_type == "application/pdf" or file_name.endswith(".pdf"):
        return _parse_pdf(uploaded_file)
    elif file_name.endswith(".docx") or "word" in file_type:
        return _parse_docx(uploaded_file)
    else:
        # Try txt as fallback
        try:
            return uploaded_file.read().decode("utf-8", errors="ignore")
        except Exception:
            raise ValueError(f"Unsupported file type: {file_type}")


def _parse_txt(uploaded_file) -> str:
    """Parse plain text file."""
    content = uploaded_file.read()
    for encoding in ["utf-8", "latin-1", "cp1252"]:
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="replace")


def _parse_pdf(uploaded_file) -> str:
    """Parse PDF file using PyPDF2 or pdfplumber."""
    try:
        import pdfplumber
        with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
            text_parts = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
            return "\n".join(text_parts)
    except ImportError:
        pass

    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n".join(text_parts)
    except ImportError:
        pass

    raise ImportError(
        "PDF parsing requires pdfplumber or PyPDF2. "
        "Install with: pip install pdfplumber"
    )


def _parse_docx(uploaded_file) -> str:
    """Parse DOCX file using python-docx."""
    try:
        import docx
        doc = docx.Document(io.BytesIO(uploaded_file.read()))
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        return "\n".join(paragraphs)
    except ImportError:
        raise ImportError(
            "DOCX parsing requires python-docx. "
            "Install with: pip install python-docx"
        )
