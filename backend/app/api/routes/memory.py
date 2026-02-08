"""
Memory and document management endpoints.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import List
import uuid
import logging
from pathlib import Path
import aiofiles

from app.models.schemas import (
    DocumentUploadResponse,
    MemoryQuery,
    MemorySearchResponse,
    MemoryResult
)
from app.config import settings
from app.services.rag_service import rag_service
from app.database import sqlite_db
from app.services import data_ingestion

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    tags: str = Form(default="")
):
    """
    Upload and process a document.
    
    Supports: PDF, TXT, MD, DOCX
    """
    try:
        # Validate file type
        file_ext = Path(file.filename).suffix.lower()
        supported_types = {'.pdf', '.txt', '.md', '.docx'}
        
        if file_ext not in supported_types:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Supported: {', '.join(supported_types)}"
            )
        
        # Check file size
        content = await file.read()
        file_size = len(content)
        
        if file_size > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE_MB}MB"
            )
        
        # Save file
        document_id = str(uuid.uuid4())
        upload_dir = Path(settings.UPLOAD_DIRECTORY)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = upload_dir / f"{document_id}{file_ext}"
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        logger.info(f"Saved file: {file_path}")
        
        # Extract text
        logger.info(f"Extracting text from {file.filename}...")
        text = await data_ingestion.extract_text(str(file_path), file_ext)
        
        if not text or len(text.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from document"
            )
        
        # Prepare metadata
        tag_list = [t.strip() for t in tags.split(',') if t.strip()]
        
        metadata = {
            "document_id": document_id,
            "filename": file.filename,
            "file_type": file_ext[1:],  # Remove dot
            "file_size": file_size,
            "source": "upload",
            "tags": ",".join(tag_list) if tag_list else ""
        }
        
        # Process and store document
        logger.info("Processing document chunks...")
        chunks = rag_service.process_document(text, metadata)
        
        # Store in SQLite
        sqlite_db.add_document(
            document_id=document_id,
            filename=file.filename,
            file_type=metadata["file_type"],
            file_size=file_size,
            chunks_count=len(chunks),
            source="upload",
            metadata=metadata
        )
        
        logger.info(f"Document processed: {len(chunks)} chunks created")
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            chunks_created=len(chunks),
            status="success",
            message=f"Document uploaded and processed successfully. Created {len(chunks)} chunks."
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search", response_model=MemorySearchResponse)
async def search_memory(query: MemoryQuery):
    """
    Search through memory/documents.
    """
    try:
        logger.info(f"Searching memory: {query.query[:100]}...")
        
        results = rag_service.retrieve(
            query=query.query,
            top_k=query.top_k,
            filter_metadata=query.filter_metadata
        )
        
        memory_results = [
            MemoryResult(
                content=r["content"],
                similarity_score=r["similarity_score"],
                metadata=r["metadata"],
                source_document=r["metadata"].get("filename", "Unknown")
            )
            for r in results
        ]
        
        return MemorySearchResponse(
            query=query.query,
            results=memory_results,
            total_results=len(memory_results)
        )
    
    except Exception as e:
        logger.error(f"Error searching memory: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents():
    """List all uploaded documents."""
    try:
        documents = sqlite_db.get_all_documents()
        return {"documents": documents, "total": len(documents)}
    
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{document_id}")
async def get_document_info(document_id: str):
    """Get document information."""
    try:
        stats = rag_service.get_document_stats(document_id)
        
        if stats.get("chunk_count", 0) == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return stats
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and all its chunks."""
    try:
        chunks_deleted = rag_service.delete_document(document_id)
        
        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "chunks_deleted": chunks_deleted
        }
    
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_memory_stats():
    """Get overall memory statistics."""
    try:
        from app.database.chroma_db import chroma_manager
        
        chroma_stats = chroma_manager.get_collection_stats()
        documents = sqlite_db.get_all_documents()
        
        return {
            "total_documents": len(documents),
            "total_chunks": chroma_stats.get("document_count", 0),
            "embedding_dimension": chroma_stats.get("embedding_dimension", 0),
            "documents_by_type": {}  # Could add aggregation here
        }
    
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
