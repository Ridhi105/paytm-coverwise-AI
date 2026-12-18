
import re


class PolicyAnswerGenerator:
    """
    Evidence-grounded policy answer generator.

    Retrieves relevant clauses, checks subject relevance,
    and produces simple explanations using verified policy
    wording and deterministic rules.
    """

    MIN_SIMILARITY = 0.05
    MAX_EVIDENCE = 3
    MIN_TERM_MATCH_RATIO = 0.80

    STOP_WORDS = {
        "what", "is", "the", "a", "an", "does", "do",
        "can", "i", "my", "me", "this", "that", "for",
        "to", "of", "in", "on", "under", "and", "or",
        "with", "be", "it", "are", "how", "when",
        "after", "policy", "please", "explain"
    }

    GENERIC_TERMS = {
        "waiting", "period", "cover", "covered", "coverage",
        "claim", "eligible", "excluded", "exclusion",
        "expenses", "insurance"
    }

    QUERY_WORDS = {
        "long", "many", "months", "days", "years", "year",
        "before", "after", "which", "where", "why", "there",
        "tell", "give", "information"
    }

    def __init__(self, retriever):
        if retriever is None:
            raise ValueError("A retriever instance is required.")

        self.retriever = retriever

    def _get_query_terms(self, query):
        """Extract meaningful terms from the question."""

        words = re.findall(r"[a-zA-Z0-9]+", query.lower())

        return {
            word for word in words
            if word not in self.STOP_WORDS
            and word not in self.QUERY_WORDS
        }

    def _get_specific_terms(self, query):
        """Find terms that identify the subject."""

        return self._get_query_terms(query) - self.GENERIC_TERMS

    def _calculate_relevance(self, result, specific_terms):
        """Prioritize evidence matching the actual subject."""

        text = (
            result.get("heading", "") + " " +
            result.get("text", "")
        ).lower()

        matched_terms = [
            term for term in specific_terms
            if re.search(r"\b" + re.escape(term) + r"\b", text)
        ]

        if specific_terms:
            match_ratio = len(matched_terms) / len(specific_terms)
        else:
            match_ratio = 1.0

        relevance = result.get("adjusted_score", 0)
        relevance += 0.15 * match_ratio

        if (
            result.get("query_intent") == "coverage"
            and result.get("clause_type") == "benefit"
        ):
            relevance += 0.03

        return relevance, matched_terms, match_ratio

    def _format_evidence(self, result):
        """Prepare readable evidence with page references."""

        text = result.get("text", "").strip()
        max_chars = 1800

        if len(text) > max_chars:
            text = text[:max_chars].rsplit(" ", 1)[0] + "..."

        pages = result.get("page_numbers", [])

        if pages:
            page_reference = ", ".join(str(p) for p in pages)
        else:
            page_reference = str(
                result.get("page_number", "Unknown")
            )

        return {
            "heading": result.get("heading", "Policy clause"),
            "pages": pages,
            "page_reference": page_reference,
            "clause_type": result.get("clause_type"),
            "text": text,
            "similarity_score": result.get("score"),
            "adjusted_score": result.get("adjusted_score")
        }

    def _build_simple_explanation(self, query, evidence):
        """Build a cautious explanation from exact retrieved sentences."""

        terms = self._get_specific_terms(query)
        statements = []

        for item in evidence:
            text = re.sub(r"\s+", " ", item["text"]).strip()
            candidates = re.split(r"(?<=[.!?])\s+|[\r\n]+", text)

            matching = [
                candidate.strip()
                for candidate in candidates
                if candidate.strip()
                and (
                    not terms
                    or any(
                        re.search(r"\b" + re.escape(term) + r"\b", candidate.lower())
                        for term in terms
                    )
                )
            ]

            if matching:
                statements.extend(matching[:2])
            elif candidates:
                statements.append(candidates[0].strip())

        unique_statements = list(dict.fromkeys(statements))[:4]

        if not unique_statements:
            return (
                "The retrieved clause is related to your question, but "
                "I could not extract a complete statement. Review the "
                "supporting policy wording below."
            )

        return (
            "Confirmed from the retrieved policy wording:\n\n"
            + "\n".join(f"- {statement}" for statement in unique_statements)
            + "\n\nThis is an explanation of the cited wording, not a "
            "claim decision. Check the complete policy schedule and "
            "endorsements for your circumstances."
        )

    def generate_answer(self, query):
        """Retrieve evidence and generate a simple explanation."""

        if not query or not query.strip():
            raise ValueError("Question cannot be empty.")

        if not self.retriever.is_ready:
            raise RuntimeError(
                "Index the policy document before generating answers."
            )

        retrieved = self.retriever.retrieve(
            query,
            top_k=10
        )

        if not retrieved:
            return {
                "status": "insufficient_evidence",
                "question": query,
                "simple_explanation": (
                    "I could not find sufficiently relevant "
                    "evidence in the uploaded policy. "
                    "I cannot confirm the answer."
                ),
                "answer": (
                    "I could not find sufficiently relevant "
                    "evidence in the uploaded policy. "
                    "I cannot confirm the answer."
                ),
                "evidence": []
            }

        specific_terms = self._get_specific_terms(query)
        ranked = []

        for result in retrieved:

            if result.get("score", 0) < self.MIN_SIMILARITY:
                continue

            relevance, matched_terms, match_ratio = (
                self._calculate_relevance(
                    result,
                    specific_terms
                )
            )

            if (
                specific_terms
                and match_ratio < self.MIN_TERM_MATCH_RATIO
            ):
                continue

            ranked.append((relevance, result))

        ranked.sort(
            key=lambda item: item[0],
            reverse=True
        )

        selected = [
            result for _, result in ranked[:self.MAX_EVIDENCE]
        ]

        if not selected:
            message = (
                "The retrieved policy clauses do not contain "
                "enough evidence about the specific subject "
                "in your question. I cannot confirm the answer."
            )

            return {
                "status": "insufficient_evidence",
                "question": query,
                "simple_explanation": message,
                "answer": message,
                "evidence": []
            }

        evidence = [
            self._format_evidence(result)
            for result in selected
        ]

        simple_explanation = self._build_simple_explanation(
            query,
            evidence
        )

        evidence_text = "\n\n".join(
            (
                f"**{item['heading']}** "
                f"(Page {item['page_reference']})\n"
                f"{item['text']}"
            )
            for item in evidence
        )

        answer = (
            simple_explanation
            + "\n\n---\n\n"
            + "**Supporting policy evidence**\n\n"
            + evidence_text
        )

        return {
            "status": "evidence_found",
            "question": query,
            "simple_explanation": simple_explanation,
            "answer": answer,
            "evidence": evidence
        }
