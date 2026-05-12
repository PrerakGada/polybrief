import re
import numpy as np
from gensim import corpora
from gensim.models.ldamodel import LdaModel
from scipy.spatial.distance import jensenshannon

_TOKEN = re.compile(r"[A-Za-z]{3,}")
_STOP = set("""a an and are as at be by for from has have he in is it its of on or that the to was were will with""".split())


def _tokens(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text) if t.lower() not in _STOP]


class LdaScorer:
    name = "m3_lda"
    threshold = 0.35

    def __init__(self, num_topics: int = 4, passes: int = 10, seed: int = 0) -> None:
        self.num_topics = num_topics
        self.passes = passes
        self.seed = seed

    def pairwise(self, texts: list[str]) -> np.ndarray:
        docs = [_tokens(t) for t in texts]
        dictionary = corpora.Dictionary(docs)
        corpus = [dictionary.doc2bow(d) for d in docs]
        if len(dictionary) == 0:
            return np.eye(len(texts), dtype=np.float32)
        k = min(self.num_topics, max(2, len(texts)))
        lda = LdaModel(
            corpus=corpus,
            id2word=dictionary,
            num_topics=k,
            passes=self.passes,
            random_state=self.seed,
        )
        dists = []
        for bow in corpus:
            topic_probs = np.zeros(k, dtype=np.float64)
            for topic_id, p in lda.get_document_topics(bow, minimum_probability=0.0):
                topic_probs[topic_id] = p
            s = topic_probs.sum()
            if s > 0:
                topic_probs /= s
            dists.append(topic_probs)
        n = len(texts)
        m = np.zeros((n, n), dtype=np.float32)
        for i in range(n):
            for j in range(n):
                if i == j:
                    m[i, j] = 1.0
                else:
                    jsd = jensenshannon(dists[i], dists[j], base=2.0)
                    if np.isnan(jsd):
                        jsd = 1.0
                    m[i, j] = float(1.0 - jsd)
        return m
