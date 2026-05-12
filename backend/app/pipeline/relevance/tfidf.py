import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class TfidfScorer:
    name = "m2_tfidf"
    threshold = 0.40

    def __init__(self) -> None:
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95,
        )

    def pairwise(self, texts: list[str]) -> np.ndarray:
        x = self.vectorizer.fit_transform(texts)
        sim = cosine_similarity(x)
        return np.asarray(sim, dtype=np.float32)
