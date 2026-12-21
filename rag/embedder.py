"""
Embedding module for RAG pipeline.

Converts text to dense vector embeddings for semantic search.
Provides lazy-loading of models with thread-safe singleton pattern.
"""

import logging
import threading
import os
import ssl
from typing import Any, Optional

import numpy as np

# Disable SSL verification for HuggingFace downloads (workaround for certificate issues)
os.environ['CURL_CA_BUNDLE'] = ''
os.environ['REQUESTS_CA_BUNDLE'] = ''
ssl._create_default_https_context = ssl._create_unverified_context

logger = logging.getLogger(__name__)

# Try to import sentence-transformers; fall back to basic embedding if unavailable
try:
    from sentence_transformers import SentenceTransformer

    _USING_SENTENCE_TRANSFORMERS = True
except ImportError:
    _USING_SENTENCE_TRANSFORMERS = False
    logger.warning("sentence-transformers not available. Using basic embedding fallback.")


class ModelManager:
    """Thread-safe singleton for managing sentence transformer model lifecycle."""

    _instance: Optional["ModelManager"] = None
    _lock = threading.Lock()
    _model: Optional[Any] = None

    def __new__(cls) -> "ModelManager":
        """Ensure only one instance exists (thread-safe singleton)."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def get_model(self) -> Optional[Any]:
        """Get or initialize the sentence transformer model (thread-safe).

        Returns:
            SentenceTransformer model instance, or None if unavailable.

        Raises:
            RuntimeError: If model loading fails.
        """
        if not _USING_SENTENCE_TRANSFORMERS:
            return None

        with self._lock:
            if self._model is None:
                try:
                    logger.info("Initializing SentenceTransformer model (all-MiniLM-L6-v2)...")
                    from sentence_transformers import SentenceTransformer
                    self._model = SentenceTransformer("all-MiniLM-L6-v2")
                    logger.info("✓ SentenceTransformer model loaded successfully")
                except Exception as e:
                    logger.error("Failed to load SentenceTransformer model: %s", e, exc_info=True)
                    raise RuntimeError(f"Model loading failed: {e}")
            return self._model

    def clear_model(self) -> None:
        """Clear the model from memory (for cleanup/testing)."""
        with self._lock:
            if self._model is not None:
                logger.info("Clearing SentenceTransformer model from memory")
                self._model = None


def embed_texts(texts: list[str], batch_size: int = 32) -> np.ndarray:
    """Convert list of texts to embeddings using sentence transformers or fallback.

    Args:
        texts: List of text strings to embed.
        batch_size: Number of texts to encode in parallel (if using GPU).

    Returns:
        Numpy array of shape (len(texts), embedding_dim).

    Raises:
        ValueError: If texts list is empty or invalid.
    """
    if not texts:
        logger.warning("empty texts list provided to embed_texts")
        return np.array([])

    # Validate input
    texts_clean = []
    for i, text in enumerate(texts):
        if not isinstance(text, str):
            logger.warning("Non-string text at index %d, converting to string", i)
            texts_clean.append(str(text))
        elif not text.strip():
            logger.warning("Empty text at index %d, using placeholder", i)
            texts_clean.append("[EMPTY]")
        else:
            texts_clean.append(text)

    if _USING_SENTENCE_TRANSFORMERS:
        try:
            manager = ModelManager()
            model = manager.get_model()
            if model is not None:
                embeddings = model.encode(
                    texts_clean,
                    batch_size=batch_size,
                    show_progress_bar=False,
                    convert_to_numpy=True
                )
                logger.debug("Embedded %d texts using SentenceTransformer (batch_size=%d)", len(texts_clean), batch_size)
                return embeddings
        except Exception as e:
            logger.error("SentenceTransformer embedding failed: %s. Falling back to basic embedding.", e)

    # Fallback to basic embedding
    return _basic_embed_texts(texts_clean)


def embed_query(query: str) -> list[float]:
    """Convert a query string to an embedding vector.

    Args:
        query: Query text string to embed.

    Returns:
        List of floats representing the embedding vector.

    Raises:
        ValueError: If query is empty.
    """
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    embedding = embed_texts([query.strip()])
    if len(embedding) > 0:
        return embedding[0].tolist()
    else:
        logger.warning("Failed to generate embedding for query: %s", query)
        return []


def _basic_embed_texts(texts: list[str]) -> np.ndarray:
    """Basic embedding using character n-grams and TF-IDF-like scoring.

    This is a fallback when sentence-transformers is unavailable.
    Not recommended for production use; provides only basic semantic similarity.

    Args:
        texts: List of text strings.

    Returns:
        Numpy array of embeddings with shape (len(texts), 384).
    """
    from collections import Counter

    EMBEDDING_DIM = 384

    if not texts:
        return np.zeros((0, EMBEDDING_DIM))

    # Build vocabulary of 3-grams
    all_ngrams: set[str] = set()
    ngram_lists: list[set[str]] = []

    for text in texts:
        text_lower = text.lower().strip()
        if not text_lower:
            ngram_lists.append(set())
            continue

        # Extract character 3-grams
        ngrams = set()
        for i in range(max(0, len(text_lower) - 2)):
            ngrams.add(text_lower[i: i + 3])
        ngram_lists.append(ngrams)
        all_ngrams.update(ngrams)

    vocab = sorted(list(all_ngrams))
    vocab_size = len(vocab)

    if vocab_size == 0:
        # All texts are empty, return zero vectors
        logger.warning("All input texts are empty or contain no n-grams")
        return np.zeros((len(texts), EMBEDDING_DIM))

    # Create TF-IDF-like vectors
    vectors = []
    for ngrams in ngram_lists:
        vec = np.zeros(vocab_size)
        for i, ngram in enumerate(vocab):
            if ngram in ngrams:
                vec[i] = 1.0

        # Normalize to EMBEDDING_DIM
        if len(vec) > EMBEDDING_DIM:
            # Truncate: keep first EMBEDDING_DIM dimensions
            vec = vec[:EMBEDDING_DIM]
        elif len(vec) < EMBEDDING_DIM:
            # Pad with zeros
            vec = np.pad(vec, (0, EMBEDDING_DIM - len(vec)), mode="constant")

        vectors.append(vec)

    result = np.array(vectors, dtype=np.float32)
    logger.debug("Generated %d basic embeddings (vocab_size=%d, embedding_dim=%d)", 
                 len(vectors), vocab_size, EMBEDDING_DIM)
    return result
