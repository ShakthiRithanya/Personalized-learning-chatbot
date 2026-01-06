"""
Document processing service for extracting text from various file formats
"""
import os
from typing import List, Tuple
from pathlib import Path
import PyPDF2
from pptx import Presentation
from PIL import Image
import pytesseract
try:
    from pdf2image import convert_from_path
except ImportError:
    convert_from_path = None
from app.core.config import get_settings

# Configure Tesseract path if found in standard location
tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

settings = get_settings()


class DocumentProcessor:
    """Service for processing and extracting text from documents"""
    
    def __init__(self):
        # Ensure upload directory exists
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    def process_document(self, file_path: str, file_type: str) -> List[Tuple[str, int]]:
        """
        Process a document and extract text with page numbers
        
        Args:
            file_path: Path to the document file
            file_type: Type of file (pdf, ppt, image, text)
            
        Returns:
            List of tuples (text, page_number)
        """
        if file_type == "pdf":
            return self._process_pdf(file_path)
        elif file_type == "ppt":
            return self._process_ppt(file_path)
        elif file_type == "image":
            return self._process_image(file_path)
        elif file_type == "text":
            return self._process_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    
    def _process_pdf(self, file_path: str) -> List[Tuple[str, int]]:
        """Extract text from PDF file"""
        pages = []
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    text = page.extract_text()
                    
                    # If text extraction fails, try OCR
                    if not text or len(text.strip()) < 50:
                        text = self._ocr_pdf_page(file_path, page_num)
                    
                    if text and text.strip():
                        pages.append((text.strip(), page_num))
        
        except Exception as e:
            print(f"Error processing PDF: {e}")
            # Fallback to OCR for entire PDF
            pages = self._ocr_pdf_full(file_path)
        
        return pages
    
    def _ocr_pdf_page(self, file_path: str, page_num: int) -> str:
        """Perform OCR on a specific PDF page"""
        try:
            images = convert_from_path(file_path, first_page=page_num, last_page=page_num)
            if images:
                text = pytesseract.image_to_string(images[0])
                return text
        except Exception as e:
            print(f"OCR error on page {page_num}: {e}")
        
        return ""
    
    def _ocr_pdf_full(self, file_path: str) -> List[Tuple[str, int]]:
        """Perform OCR on entire PDF"""
        pages = []
        try:
            images = convert_from_path(file_path)
            for page_num, image in enumerate(images, start=1):
                text = pytesseract.image_to_string(image)
                if text and text.strip():
                    pages.append((text.strip(), page_num))
        except Exception as e:
            print(f"Full PDF OCR error: {e}")
        
        return pages
    
    def _process_ppt(self, file_path: str) -> List[Tuple[str, int]]:
        """Extract text from PowerPoint file"""
        pages = []
        
        try:
            prs = Presentation(file_path)
            
            for slide_num, slide in enumerate(prs.slides, start=1):
                text_parts = []
                
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text:
                        text_parts.append(shape.text)
                
                if text_parts:
                    combined_text = "\n".join(text_parts)
                    pages.append((combined_text.strip(), slide_num))
        
        except Exception as e:
            print(f"Error processing PPT: {e}")
        
        return pages
    
    def _process_image(self, file_path: str) -> List[Tuple[str, int]]:
        """Extract text from image using OCR"""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            
            if text and text.strip():
                return [(text.strip(), 1)]
        
        except Exception as e:
            print(f"Error processing image: {e}")
        
        return []
    
    def _process_text(self, file_path: str) -> List[Tuple[str, int]]:
        """Read plain text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                
                if text and text.strip():
                    return [(text.strip(), 1)]
        
        except Exception as e:
            print(f"Error processing text file: {e}")
        
        return []
    
    def chunk_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Input text to chunk
            chunk_size: Size of each chunk in characters
            overlap: Number of overlapping characters between chunks
            
        Returns:
            List of text chunks
        """
        chunk_size = chunk_size or settings.CHUNK_SIZE
        overlap = overlap or settings.CHUNK_OVERLAP
        
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk.rfind('.')
                last_newline = chunk.rfind('\n')
                break_point = max(last_period, last_newline)
                
                if break_point > chunk_size // 2:  # Only break if we're past halfway
                    chunk = chunk[:break_point + 1]
                    end = start + break_point + 1
            
            chunks.append(chunk.strip())
            start = end - overlap
        
        return [c for c in chunks if c]  # Filter empty chunks


# Global instance
document_processor = DocumentProcessor()
