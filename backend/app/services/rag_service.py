"""
RAG (Retrieval Augmented Generation) Service for NeuralJournal.
Handles document processing, chunking, and retrieval.
"""
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Dict, Any, Optional
import logging
import uuid
from datetime import datetime

from app.config import settings
from app.services.embedding_service import embedding_service
from app.database.chroma_db import chroma_manager

logger = logging.getLogger(__name__)


class RAGService:
    """Service for RAG operations."""
    
    def __init__(self):
        """Initialize RAG service."""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        logger.info("RAG Service initialized")
    
    def process_document(
        self,
        text: str,
        metadata: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Process a document: chunk, embed, and store.
        
        Args:
            text: Document text
            metadata: Document metadata
            
        Returns:
            List of created chunks with IDs
        """
        try:
            # Split into chunks
            chunks = self.text_splitter.split_text(text)
            logger.info(f"Split document into {len(chunks)} chunks")
            
            if not chunks:
                logger.warning("No chunks created from document")
                return []
            
            # Generate embeddings
            embeddings = embedding_service.encode(chunks, show_progress=False)
            
            # Prepare chunk data
            chunk_data = []
            document_id = metadata.get("document_id", str(uuid.uuid4()))
            
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                chunk_id = f"{document_id}_chunk_{i}"
                
                chunk_metadata = {
                    **metadata,
                    "chunk_index": i,
                    "chunk_id": chunk_id,
                    "total_chunks": len(chunks),
                    "created_at": datetime.utcnow().isoformat()
                }
                
                chunk_data.append({
                    "id": chunk_id,
                    "content": chunk,
                    "embedding": embedding.tolist(),
                    "metadata": chunk_metadata
                })
            
            # Store in ChromaDB
            chroma_manager.add_documents(
                documents=[c["content"] for c in chunk_data],
                embeddings=[c["embedding"] for c in chunk_data],
                metadatas=[c["metadata"] for c in chunk_data],
                ids=[c["id"] for c in chunk_data]
            )
            
            logger.info(f"Successfully processed and stored {len(chunks)} chunks")
            
            return chunk_data
            
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            raise
    
    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict[str, Any]] = None,
        similarity_threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: Search query
            top_k: Number of results to return
            filter_metadata: Metadata filters
            similarity_threshold: Minimum similarity score
            
        Returns:
            List of retrieved documents with metadata and scores
        """
        try:
            k = top_k or settings.TOP_K_RESULTS
            threshold = similarity_threshold or settings.SIMILARITY_THRESHOLD
            
            logger.debug(f"Retrieving top {k} results for query: {query[:100]}...")
            
            # Generate query embedding
            query_embedding = embedding_service.encode_single(query)
            
            # Query ChromaDB
            results = chroma_manager.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=k,
                where=filter_metadata
            )
            
            # Format results
            formatted_results = []
            
            if results and results.get("ids") and len(results["ids"][0]) > 0:
                ids = results["ids"][0]
                documents = results["documents"][0]
                metadatas = results["metadatas"][0]
                distances = results["distances"][0]
                
                for doc_id, doc, metadata, distance in zip(ids, documents, metadatas, distances):
                    # Convert distance to similarity (ChromaDB returns L2 distance)
                    # For cosine similarity: similarity = 1 - (distance / 2)
                    similarity = 1 - (distance / 2)
                    
                    # Filter by threshold
                    if similarity >= threshold:
                        formatted_results.append({
                            "id": doc_id,
                            "content": doc,
                            "metadata": metadata,
                            "similarity_score": float(similarity),
                            "distance": float(distance)
                        })
            
            logger.info(f"Retrieved {len(formatted_results)} results above threshold {threshold}")
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            raise
    
    def format_context(self, results: List[Dict[str, Any]]) -> str:
        """
        Format retrieved results into context string for LLM.
        
        Args:
            results: Retrieved documents
            
        Returns:
            Formatted context string
        """
        if not results:
            return "No relevant information found in memory."
        
        context_parts = []
        
        for i, result in enumerate(results, 1):
            content = result["content"]
            metadata = result["metadata"]
            score = result["similarity_score"]
            
            # Extract source information
            source = metadata.get("filename", metadata.get("source", "Unknown"))
            doc_type = metadata.get("file_type", "document")
            
            context_parts.append(
                f"[Source {i}: {source} ({doc_type}) | Relevance: {score:.2f}]\n"
                f"{content}\n"
            )
        
        return "\n---\n".join(context_parts)
    
    def delete_document(self, document_id: str) -> int:
        """
        Delete all chunks of a document.
        
        Args:
            document_id: Document ID
            
        Returns:
            Number of chunks deleted
        """
        try:
            # Query for all chunks of this document
            results = chroma_manager.collection.get(
                where={"document_id": document_id}
            )
            
            if results and results.get("ids"):
                chunk_ids = results["ids"]
                chroma_manager.delete_documents(chunk_ids)
                logger.info(f"Deleted {len(chunk_ids)} chunks for document {document_id}")
                return len(chunk_ids)
            
            logger.warning(f"No chunks found for document {document_id}")
            return 0
            
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            raise
    
    def get_document_stats(self, document_id: str) -> Dict[str, Any]:
        """
        Get statistics for a document.
        
        Args:
            document_id: Document ID
            
        Returns:
            Document statistics
        """
        try:
            results = chroma_manager.collection.get(
                where={"document_id": document_id}
            )
            
            if results and results.get("ids"):
                return {
                    "document_id": document_id,
                    "chunk_count": len(results["ids"]),
                    "chunk_ids": results["ids"]
                }
            
            return {
                "document_id": document_id,
                "chunk_count": 0,
                "chunk_ids": []
            }
            
        except Exception as e:
            logger.error(f"Error getting document stats: {e}")
            return {}


# Global RAG service instance
rag_service = RAGService()
