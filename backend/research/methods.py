"""Independent job-by-document score matrices. Columns follow the dataset's sorted IDs."""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
from baseline.engine import configuration, preprocess

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "c9745ed1d9f207416be6d2e6f8de32d1f16199bf"


def keyword(jobs, documents):
    cfg = configuration()

    def terms(text):
        return set(preprocess(text, cfg))

    docs = [terms(text) for text in documents]
    queries = [terms(text) for text in jobs]
    return np.array(
        [[len(q & d) / len(q) if q else 0.0 for d in docs] for q in queries]
    )


def tfidf(jobs, documents, profile):
    cfg = configuration(profile)

    def tokens(texts):
        return [" ".join(preprocess(text, cfg)) for text in texts]

    docs = tokens(documents)
    if not any(docs):
        return np.zeros((len(jobs), len(docs)))
    vectorizer = TfidfVectorizer(
        tokenizer=str.split, token_pattern=None, lowercase=False, **cfg["vectorizer"]
    )
    vectorizer.fit(sorted(set(docs)))
    weighting = cfg["weighting"]
    weights = [
        weighting["weights"].get(word, weighting["default"])
        for word in vectorizer.get_feature_names_out()
    ]

    def vectors(values):
        return normalize(vectorizer.transform(values).multiply(weights).tocsr())

    return (vectors(tokens(jobs)) @ vectors(docs).T).toarray().clip(0, 1)


def transformer(jobs, documents, encoder=None, allow_download=False):
    if encoder is None:
        from sentence_transformers import SentenceTransformer

        encoder = SentenceTransformer(
            MODEL,
            revision=REVISION,
            device="cpu",
            local_files_only=not allow_download,
            trust_remote_code=False,
        )
    texts = jobs + documents
    distinct = list(dict.fromkeys(texts))
    embeddings = encoder.encode(
        distinct, batch_size=8, convert_to_numpy=True, show_progress_bar=False
    )
    vectors = normalize(np.asarray(embeddings))
    lookup = {text: i for i, text in enumerate(distinct)}
    return (
        vectors[[lookup[t] for t in jobs]] @ vectors[[lookup[t] for t in documents]].T
    ).clip(-1, 1)
