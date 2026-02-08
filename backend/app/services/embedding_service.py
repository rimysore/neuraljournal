"""
Embedding Service for NeuralJournal.
Handles text-to-vector conversion using sentence transformers.
"""
from sentence_transformers import SentenceTransformer
from typing import List, Union
import logging
import numpy as np
from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating text embeddings."""
    
    def __init__(self):
        """Initialize sentence transformer model."""
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.dimension = settings.EMBEDDING_DIMENSION
        logger.info(f"Embedding model loaded. Dimension: {self.dimension}")
    
    def encode(
        self,
        texts: Union[str, List[str]],
        batch_size: int = 32,
        show_progress: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for text(s).
        
        Args:
            texts: Single text or list of texts
            batch_size: Batch size for encoding
            show_progress: Whether to show progress bar
            
        Returns:
            Numpy array of embeddings
        """
        try:
            if isinstance(texts, str):
                texts = [texts]
            
            logger.debug(f"Encoding {len(texts)} texts")
            
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                convert_to_numpy=True
            )
            
            logger.debug(f"Generated embeddings with shape: {embeddings.shape}")
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            raise
    
    def encode_single(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to encode
            
        Returns:
            1D numpy array of embedding
        """
        embeddings = self.encode(text)
        return embeddings[0] if len(embeddings.shape) > 1 else embeddings
    
    def compute_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score (0-1)
        """
        try:
            # Normalize vectors
            norm1 = np.linalg.norm(embedding1)
            norm2 = np.linalg.norm(embedding2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            # Cosine similarity
            similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)
            
            # Ensure result is between 0 and 1
            similarity = max(0.0, min(1.0, float(similarity)))
            
            return similarity
            
        except Exception as e:
            logger.error(f"Error computing similarity: {e}")
            return 0.0
    
    def batch_similarities(
        self,
        query_embedding: np.ndarray,
        doc_embeddings: np.ndarray
    ) -> np.ndarray:
        """
        Compute similarities between a query and multiple documents.
        
        Args:
            query_embedding: Query embedding vector
            doc_embeddings: Array of document embeddings
            
        Returns:
            Array of similarity scores
        """
        try:
            # Normalize query
            query_norm = query_embedding / np.linalg.norm(query_embedding)
            
            # Normalize documents
            doc_norms = doc_embeddings / np.linalg.norm(
                doc_embeddings,
                axis=1,
                keepdims=True
            )
            
            # Compute similarities
            similarities = np.dot(doc_norms, query_norm)
            
            return similarities
            
        except Exception as e:
            logger.error(f"Error computing batch similarities: {e}")
            return np.zeros(len(doc_embeddings))
    
    @property
    def model_name(self) -> str:
        """Get the model name."""
        return settings.EMBEDDING_MODEL
    
    @property
    def embedding_dimension(self) -> int:
        """Get the embedding dimension."""
        return self.dimension


# Global embedding service instance
embedding_service = EmbeddingService()
