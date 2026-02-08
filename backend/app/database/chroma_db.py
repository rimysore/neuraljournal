"""
ChromaDB Manager for NeuralJournal.
Handles vector storage and retrieval.
"""
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import logging
from app.config import settings as app_settings

logger = logging.getLogger(__name__)


class ChromaDBManager:
    """Manager for ChromaDB vector database operations."""
    
    def __init__(self):
        """Initialize ChromaDB client."""
        self.client = None
        self.collection = None
        self.initialized = False
    
    def initialize(self):
        """Initialize ChromaDB client and collection."""
        try:
            logger.info("Initializing ChromaDB...")
            
            # Create persistent client
            self.client = chromadb.PersistentClient(
                path=app_settings.CHROMA_PERSIST_DIRECTORY,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=app_settings.CHROMA_COLLECTION_NAME,
                metadata={"description": "NeuralJournal memory storage"}
            )
            
            self.initialized = True
            count = self.collection.count()
            logger.info(f"ChromaDB initialized. Collection: {app_settings.CHROMA_COLLECTION_NAME}, Documents: {count}")
            
        except Exception as e:
            logger.error(f"Error initializing ChromaDB: {e}")
            raise
    
    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> None:
        """
        Add documents to the collection.
        
        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: Optional metadata for each document
            ids: Optional custom IDs for documents
        """
        if not self.initialized:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")
        
        try:
            import uuid
            
            # Generate IDs if not provided
            if ids is None:
                ids = [str(uuid.uuid4()) for _ in range(len(documents))]
            
            # Add default metadata if not provided
            if metadatas is None:
                metadatas = [{}] * len(documents)
            
            logger.debug(f"Adding {len(documents)} documents to ChromaDB")
            
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            logger.info(f"Successfully added {len(documents)} documents")
            
        except Exception as e:
            logger.error(f"Error adding documents to ChromaDB: {e}")
            raise
    
    def query(
        self,
        query_embeddings: List[List[float]],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        where_document: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Query the collection.
        
        Args:
            query_embeddings: Query embedding vectors
            n_results: Number of results to return
            where: Metadata filters
            where_document: Document content filters
            
        Returns:
            Query results
        """
        if not self.initialized:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")
        
        try:
            logger.debug(f"Querying ChromaDB for {n_results} results")
            
            results = self.collection.query(
                query_embeddings=query_embeddings,
                n_results=n_results,
                where=where,
                where_document=where_document,
                include=["documents", "metadatas", "distances"]
            )
            
            logger.debug(f"Query returned {len(results.get('ids', [[]])[0])} results")
            
            return results
            
        except Exception as e:
            logger.error(f"Error querying ChromaDB: {e}")
            raise
    
    def delete_documents(self, ids: List[str]) -> None:
        """
        Delete documents by ID.
        
        Args:
            ids: List of document IDs to delete
        """
        if not self.initialized:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")
        
        try:
            logger.debug(f"Deleting {len(ids)} documents from ChromaDB")
            self.collection.delete(ids=ids)
            logger.info(f"Successfully deleted {len(ids)} documents")
            
        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            raise
    
    def update_documents(
        self,
        ids: List[str],
        documents: Optional[List[str]] = None,
        embeddings: Optional[List[List[float]]] = None,
        metadatas: Optional[List[Dict[str, Any]]] = None
    ) -> None:
        """
        Update existing documents.
        
        Args:
            ids: Document IDs to update
            documents: New document texts
            embeddings: New embeddings
            metadatas: New metadata
        """
        if not self.initialized:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")
        
        try:
            logger.debug(f"Updating {len(ids)} documents in ChromaDB")
            
            self.collection.update(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )
            
            logger.info(f"Successfully updated {len(ids)} documents")
            
        except Exception as e:
            logger.error(f"Error updating documents: {e}")
            raise
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get collection statistics.
        
        Returns:
            Collection stats
        """
        if not self.initialized:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")
        
        try:
            count = self.collection.count()
            
            return {
                "name": app_settings.CHROMA_COLLECTION_NAME,
                "document_count": count,
                "embedding_dimension": app_settings.EMBEDDING_DIMENSION
            }
            
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}
    
    def reset_collection(self) -> None:
        """
        Reset (delete all documents from) the collection.
        WARNING: This deletes all data!
        """
        if not self.initialized:
            raise RuntimeError("ChromaDB not initialized. Call initialize() first.")
        
        try:
            logger.warning("Resetting ChromaDB collection - all data will be deleted!")
            self.client.delete_collection(app_settings.CHROMA_COLLECTION_NAME)
            self.collection = self.client.create_collection(
                name=app_settings.CHROMA_COLLECTION_NAME,
                metadata={"description": "NeuralJournal memory storage"}
            )
            logger.info("Collection reset complete")
            
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            raise


# Global ChromaDB manager instance
chroma_manager = ChromaDBManager()
