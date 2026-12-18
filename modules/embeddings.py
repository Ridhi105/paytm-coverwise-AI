
from sklearn.feature_extraction.text import TfidfVectorizer


class PolicyVectorizer:
    """
    Converts policy clauses into TF-IDF vectors
    for keyword-based information retrieval.
    """

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=20000
        )

        self.is_fitted = False

    def fit(self, documents):
        """
        Learn vocabulary and IDF weights from policy documents.
        """
        if not documents:
            raise ValueError("No policy documents provided.")

        self.matrix = self.vectorizer.fit_transform(documents)
        self.is_fitted = True

        return self.matrix

    def transform(self, queries):
        """
        Convert new questions into TF-IDF vectors.
        """
        if not self.is_fitted:
            raise RuntimeError(
                "Vectorizer must be fitted before transformation."
            )

        return self.vectorizer.transform(queries)

    def fit_transform(self, documents):
        """
        Fit the vectorizer and return document vectors.
        """
        return self.fit(documents)

    def get_feature_names(self):
        """
        Return the learned vocabulary.
        """
        if not self.is_fitted:
            raise RuntimeError("Vectorizer has not been fitted.")

        return self.vectorizer.get_feature_names_out()
