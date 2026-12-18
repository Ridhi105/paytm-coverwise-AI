
from sklearn.metrics.pairwise import cosine_similarity

from modules.embeddings import PolicyVectorizer


MIN_SIMILARITY = 0.05


def classify_clause(chunk):
    """Classify a policy clause using its heading and content."""

    heading = chunk.get("heading", "").lower().strip()
    text = chunk.get("text", "").lower()

    # Waiting-period clauses
    if "waiting period" in heading:
        return "waiting_period"

    # Exclusions
    if (
        "excl" in heading
        or "exclusion" in heading
        or heading.startswith("e. exclusions")
    ):
        return "exclusion"

    # Benefits and coverage
    if (
        "benefits covered" in heading
        or "benefit" in heading
        or "room rent expenses" in heading
        or "no limit for room rent" in heading
    ):
        return "benefit"

    # Definitions
    if (
        " means " in text[:500]
        or " it means " in text[:500]
        or "definition" in heading
    ):
        return "definition"

    return "general_condition"


def detect_query_intent(query):
    """Identify the type of evidence required by a question."""

    query = query.lower()

    if any(word in query for word in [
        "waiting period",
        "how long",
        "when can i claim",
        "after how many months"
    ]):
        return "waiting_period"

    if any(word in query for word in [
        "excluded",
        "exclusion",
        "not covered",
        "what is excluded"
    ]):
        return "exclusion"

    if any(word in query for word in [
        "maternity",
        "childbirth",
        "caesarean",
        "miscarriage"
    ]):
        return "maternity"

    if any(word in query for word in [
        "room rent",
        "room-rent",
        "icu",
        "hospital room"
    ]):
        return "room_rent"

    if any(word in query for word in [
        "portability",
        "previous insurance",
        "previous coverage"
    ]):
        return "portability"

    if any(word in query for word in [
        "covered",
        "coverage",
        "claim",
        "eligible",
        "can i get",
        "does the policy cover"
    ]):
        return "coverage"

    return "general"


class HybridRetriever:
    """
    TF-IDF retrieval with rule-based intent-aware reranking.

    This implementation uses keyword similarity and
    clause classification, not neural semantic embeddings.
    """

    def __init__(self, top_k=5):
        if top_k < 1:
            raise ValueError("top_k must be at least 1.")

        self.top_k = top_k
        self.vectorizer = PolicyVectorizer()
        self.chunks = []
        self.document_matrix = None
        self.is_ready = False

    def index_documents(self, chunks):
        """Prepare policy chunks and create the retrieval index."""

        if not chunks:
            raise ValueError("No policy chunks provided.")

        self.chunks = []

        for chunk in chunks:
            if not chunk.get("text", "").strip():
                continue

            indexed_chunk = chunk.copy()
            indexed_chunk["clause_type"] = classify_clause(
                indexed_chunk
            )

            self.chunks.append(indexed_chunk)

        if not self.chunks:
            raise ValueError(
                "No valid text found in policy chunks."
            )

        documents = [
            f"{chunk.get('heading', '')} {chunk['text']}"
            for chunk in self.chunks
        ]

        self.document_matrix = self.vectorizer.fit(documents)
        self.is_ready = True

        return len(self.chunks)

    def retrieve(self, query, top_k=None):
        """Retrieve and rerank relevant policy clauses."""

        if not self.is_ready:
            raise RuntimeError(
                "Index documents before performing retrieval."
            )

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        limit = top_k if top_k is not None else self.top_k

        if limit < 1:
            raise ValueError("top_k must be at least 1.")

        # Convert the question into a TF-IDF vector.
        query_vector = self.vectorizer.transform([query])

        # Calculate original similarity scores.
        scores = cosine_similarity(
            query_vector,
            self.document_matrix
        ).flatten()

        # Detect query intent.
        intent = detect_query_intent(query)

        # Keep only meaningful similarity matches.
        valid_indices = [
            index
            for index, score in enumerate(scores)
            if score >= MIN_SIMILARITY
        ]

        # Apply intent-aware reranking.
        adjusted_scores = scores.copy()

        for index in valid_indices:

            chunk = self.chunks[index]
            clause_type = chunk["clause_type"]
            heading = chunk["heading"].lower()

            if intent == "waiting_period":

                if clause_type == "waiting_period":
                    adjusted_scores[index] += 0.15

                elif (
                    clause_type == "exclusion"
                    and "pre-existing diseases" in heading
                ):
                    adjusted_scores[index] += 0.12

            elif intent == "exclusion":

                if clause_type == "exclusion":
                    adjusted_scores[index] += 0.15

            elif intent == "coverage":

                if clause_type in ["benefit", "exclusion"]:
                    adjusted_scores[index] += 0.10

                elif clause_type == "definition":
                    adjusted_scores[index] -= 0.05

            elif intent == "maternity":
                if "maternity" in heading or "maternity" in chunk["text"].lower():
                    adjusted_scores[index] += 0.15

            elif intent == "room_rent":
                if "room rent" in heading or "room rent" in chunk["text"].lower():
                    adjusted_scores[index] += 0.15

            elif intent == "portability":
                if "portability" in heading or "portability" in chunk["text"].lower():
                    adjusted_scores[index] += 0.15

        # Sort valid matches using adjusted scores.
        ranked_indices = sorted(
            valid_indices,
            key=lambda index: adjusted_scores[index],
            reverse=True
        )[:limit]

        # Prepare final retrieval results.
        results = []

        for index in ranked_indices:

            chunk = self.chunks[index]

            results.append({
                "chunk_id": chunk["chunk_id"],
                "heading": chunk["heading"],
                "page_number": chunk["page_number"],
                "page_end": chunk["page_end"],
                "page_numbers": chunk["page_numbers"],
                "text": chunk["text"],
                "score": round(float(scores[index]), 4),
                "adjusted_score": round(
                    float(adjusted_scores[index]), 4
                ),
                "clause_type": chunk["clause_type"],
                "query_intent": intent
            })

        return results
