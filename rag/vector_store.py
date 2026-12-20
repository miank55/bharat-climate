"""
Vector Store for Bharat Climate Sentinel RAG pipeline.

Manages ChromaDB persistence, document ingestion, and semantic search.
"""

import logging
import os
from typing import Any

import chromadb
from chromadb.config import Settings

from rag.document_loader import load_and_chunk_all
from rag.embedder import embed_texts, embed_query

logger = logging.getLogger(__name__)

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
COLLECTION_NAME = "bharat_climate_reports"


class VectorStore:
    """ChromaDB-backed vector store for climate event documents.

    Provides ingestion, persistence, and semantic search capabilities.
    """

    def __init__(self, persist_dir: str = CHROMA_PERSIST_DIR) -> None:
        """Initialise ChromaDB client and get or create collection.

        Args:
            persist_dir: Directory path for ChromaDB persistence.
        """
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)
        logger.info("Initialising ChromaDB at: %s", persist_dir)
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            "Collection '%s' ready. Documents: %d",
            COLLECTION_NAME,
            self.collection.count(),
        )

    def ingest_documents(
        self,
        reports_dir: str,
        chunk_size: int = 400,
        overlap: int = 50,
        force_reingest: bool = False,
    ) -> int:
        """Load, chunk, embed, and store documents from the reports directory.

        Args:
            reports_dir: Path to directory containing .txt report files.
            chunk_size: Words per chunk.
            overlap: Overlap words between consecutive chunks.
            force_reingest: If True, delete existing collection and re-ingest.

        Returns:
            Number of chunks ingested.
        """
        if force_reingest:
            logger.info("Force reingest: deleting existing collection.")
            self.client.delete_collection(COLLECTION_NAME)
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

        existing_count = self.collection.count()
        if existing_count > 0 and not force_reingest:
            logger.info("Collection already has %d documents. Skipping ingest.", existing_count)
            return existing_count

        chunks = load_and_chunk_all(reports_dir, chunk_size=chunk_size, overlap=overlap)
        if not chunks:
            logger.warning("No chunks to ingest.")
            return 0

        texts = [c["text"] for c in chunks]
        embeddings = embed_texts(texts)
        ids = [c["chunk_id"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        # ChromaDB upsert in batches of 100
        batch_size = 100
        for i in range(0, len(chunks), batch_size):
            batch_ids = ids[i: i + batch_size]
            batch_embeddings = embeddings[i: i + batch_size].tolist()
            batch_texts = texts[i: i + batch_size]
            batch_meta = metadatas[i: i + batch_size]
            self.collection.upsert(
                ids=batch_ids,
                embeddings=batch_embeddings,
                documents=batch_texts,
                metadatas=batch_meta,
            )
            logger.debug("Upserted batch %d–%d", i, i + len(batch_ids))

        total = self.collection.count()
        logger.info("Ingestion complete. Total documents in collection: %d", total)
        return total

    def search(
        self,
        query: str,
        n_results: int = 5,
        event_type_filter: str | None = None,
    ) -> list[dict[str, Any]]:
        """Semantic search for relevant historical climate events.

        Args:
            query: Natural language search query.
            n_results: Maximum number of results to return.
            event_type_filter: Optional filter by event type (e.g., 'Heatwave').

        Returns:
            List of result dictionaries with text, metadata, distance keys.
        """
        if self.collection.count() == 0:
            logger.warning("Collection is empty. Run ingest_documents first.")
            return []

        query_embedding = embed_query(query)

        where_filter: dict[str, Any] | None = None
        if event_type_filter:
            # Stored metadata uses title-case labels (for example, "Heatwave"),
            # while the API accepts lower-case values. Normalize at the boundary.
            canonical_types = {
                "heatwave": "Heatwave",
                "drought": "Drought",
                "flood": "Flood",
                "cyclone": "Cyclone",
            }
            normalized_type = canonical_types.get(event_type_filter.strip().lower())
            if normalized_type is None:
                raise ValueError(
                    "event_type_filter must be one of: heatwave, drought, flood, cyclone"
                )
            where_filter = {"event_type": {"$eq": normalized_type}}

        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(n_results, self.collection.count()),
                where=where_filter,
                include=["documents", "metadatas", "distances"],
            )
        except Exception as e:
            logger.error("ChromaDB query failed: %s", e)
            return []

        output: list[dict[str, Any]] = []
        if results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0]
            dists = results["distances"][0]
            for doc, meta, dist in zip(docs, metas, dists):
                similarity = max(0.0, 1.0 - dist)
                output.append({
                    "text": doc,
                    "metadata": meta,
                    "similarity_score": round(similarity, 4),
                    "distance": round(dist, 4),
                })

        logger.info("Search for '%s' returned %d results", query, len(output))
        return output

    def collection_count(self) -> int:
        """Return number of documents currently in the collection.

        Returns:
            Integer count of stored documents.
        """
        return self.collection.count()


def retrieve_historical_events(
    query: str,
    n_results: int = 5,
    event_type_filter: str | None = None,
    reports_dir: str | None = None,
) -> list[dict[str, Any]]:
    """Convenience function to retrieve historical events using semantic search.

    Initialises VectorStore, ingests documents if necessary, and runs search.

    Args:
        query: Natural language query string.
        n_results: Number of results to return.
        event_type_filter: Optional event type to filter by.
        reports_dir: Optional path override for reports directory.

    Returns:
        List of relevant historical event chunks with metadata.
    """
    dir_path = reports_dir or os.getenv("REPORTS_DIR", "data/reports")
    vs = VectorStore()
    if vs.collection_count() == 0:
        logger.info("Empty collection detected. Ingesting documents from: %s", dir_path)
        vs.ingest_documents(dir_path)
    return vs.search(query, n_results=n_results, event_type_filter=event_type_filter)