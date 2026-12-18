"""Compatibility exports for the existing policy search API."""

from modules.hybrid_retriever import (
    HybridRetriever,
    classify_clause,
    detect_query_intent,
)


__all__ = [
    "HybridRetriever",
    "classify_clause",
    "detect_query_intent",
]