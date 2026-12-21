"""
Document loading and chunking for RAG pipeline.

Loads climate reports and chunks them with sliding window overlap.
"""

import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def load_and_chunk_all(
    reports_dir: str,
    chunk_size: int = 400,
    overlap: int = 50,
) -> list[dict[str, Any]]:
    """Load all .txt files from reports directory and chunk them.

    Args:
        reports_dir: Path to directory containing .txt report files.
        chunk_size: Number of words per chunk.
        overlap: Number of overlapping words between consecutive chunks.

    Returns:
        List of chunk dictionaries with keys: text, chunk_id, metadata.
    """
    chunks: list[dict[str, Any]] = []
    chunk_counter = 0

    reports_path = Path(reports_dir)
    if not reports_path.exists():
        logger.warning("Reports directory not found: %s", reports_dir)
        return chunks

    txt_files = list(reports_path.glob("*.txt"))
    logger.info("Found %d .txt files in %s", len(txt_files), reports_dir)

    for file_path in txt_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            if not content.strip():
                logger.debug("Skipping empty file: %s", file_path.name)
                continue

            words = content.split()
            file_chunks = _chunk_text(
                words,
                file_path.name,
                chunk_size=chunk_size,
                overlap=overlap,
            )

            for chunk_idx, chunk in enumerate(file_chunks):
                chunk_counter += 1
                chunks.append({
                    "text": chunk,
                    "chunk_id": f"doc_{chunk_counter}",
                    "metadata": {
                        "source_file": file_path.name,
                        "chunk_index": chunk_idx,
                        "event_type": _infer_event_type(chunk),
                        "data_type": "retrieved_document",
                        "source_attribution": f"Local report: {file_path.name}",
                    },
                })

            logger.debug("Chunked %s into %d pieces", file_path.name, len(file_chunks))

        except Exception as e:
            logger.error("Failed to process file %s: %s", file_path.name, e)
            continue

    logger.info("Total chunks created: %d", len(chunks))
    return chunks


def _chunk_text(
    words: list[str],
    source: str,
    chunk_size: int = 400,
    overlap: int = 50,
) -> list[str]:
    """Chunk a word list using sliding window with overlap.

    Args:
        words: List of words to chunk.
        source: Source file name (for logging).
        chunk_size: Number of words per chunk.
        overlap: Number of overlapping words between chunks.

    Returns:
        List of text chunks.
    """
    chunks: list[str] = []
    step = chunk_size - overlap

    if len(words) <= chunk_size:
        return [" ".join(words)]

    for i in range(0, len(words) - chunk_size + 1, step):
        chunk = " ".join(words[i: i + chunk_size])
        chunks.append(chunk)

    # Handle remaining text
    remaining = len(words) % step
    if remaining > 0 and len(words) > chunk_size:
        last_chunk = " ".join(words[-chunk_size:])
        if last_chunk != chunks[-1]:
            chunks.append(last_chunk)

    return chunks


def _infer_event_type(text: str) -> str:
    """Infer climate event type from text content.

    Args:
        text: Text chunk to analyse.

    Returns:
        Event type string (Heatwave, Drought, Flood, Cyclone, Unknown).
    """
    text_lower = text.lower()

    if any(word in text_lower for word in ["heatwave", "heat wave", "extreme heat", "temperature"]):
        return "Heatwave"
    elif any(word in text_lower for word in ["drought", "dry", "desiccation", "vegetation stress"]):
        return "Drought"
    elif any(word in text_lower for word in ["flood", "inundation", "water", "rain"]):
        return "Flood"
    elif any(word in text_lower for word in ["cyclone", "hurricane", "typhoon", "storm", "wind"]):
        return "Cyclone"

    return "Unknown"
