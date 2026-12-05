"""Deterministic, corpus-relative TF-IDF ranking. No Django or network dependency."""

import json
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from importlib.metadata import version
from pathlib import Path

import numpy as np
import simplemma
from nltk.stem import SnowballStemmer
from nltk.tokenize import RegexpTokenizer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.preprocessing import normalize

TOKENIZER = RegexpTokenizer(r"\.net\b|\w+(?:\.\w+)*(?:\+\+|#)?")
STEMMER = SnowballStemmer("english")
MAX_CHARS = 500_000


PROFILES = json.loads(Path(__file__).with_name("profiles.json").read_text())
TECHNICAL_TERMS = frozenset(PROFILES["general-it"]["weights"])


def configuration(profile="general-it", stemming=False):
    return {
        "implementation": "weighted-tfidf/1",
        "preprocessing": "english/1",
        "profile": profile,
        "weighting": dict(
            PROFILES[profile], weights=PROFILES[profile]["weights"].copy()
        ),
        "stemming": stemming,
        "vectorizer": {"norm": "l2", "min_df": 1, "max_df": 1.0, "smooth_idf": True},
        "corpus": "unique normalized documents from eligible pairs",
        "packages": {
            p: version(p)
            for p in ("nltk", "simplemma", "scikit-learn", "numpy", "scipy")
        },
    }


@lru_cache(maxsize=8192)
def lemma(token):
    return simplemma.lemmatize(token, lang="en")


def preprocess(text, config):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    lines = dict.fromkeys(" ".join(line.split()) for line in normalized.splitlines())
    tokens = []
    for token in TOKENIZER.tokenize(" ".join(lines)):
        if token in ENGLISH_STOP_WORDS:
            continue
        if token not in TECHNICAL_TERMS and token.isalpha():
            token = lemma(token)
            if config["stemming"]:
                token = STEMMER.stem(token)
        tokens.append(token)
    return tokens


@dataclass(frozen=True)
class Pair:
    application: int
    job: str
    resume: str
    error: str = ""


@dataclass(frozen=True)
class Outcome:
    application: int
    score: float | None
    error: str = ""


def rank(pairs, config):
    docs = {}
    indices = []
    eligible = []
    failures = []

    @lru_cache(maxsize=64)
    def normalized_job(text):
        return " ".join(preprocess(text, config))

    for pair in sorted(pairs, key=lambda item: item.application):
        error = pair.error
        if not error and max(len(pair.job), len(pair.resume)) > MAX_CHARS:
            error = "Input exceeds the document limit."
        if not error:
            job = normalized_job(pair.job)
            resume = " ".join(preprocess(pair.resume, config))
            if not job or not resume:
                error = "Job or resume has no indexable terms."
        if error:
            failures.append(Outcome(pair.application, None, error))
            continue
        indices.append([docs.setdefault(doc, len(docs)) for doc in (job, resume)])
        eligible.append(pair.application)
    if not eligible:
        return failures

    vectorizer = TfidfVectorizer(
        tokenizer=str.split, token_pattern=None, lowercase=False, **config["vectorizer"]
    )
    matrix = vectorizer.fit_transform(docs.keys())
    profile = config["weighting"]
    weights = np.array(
        [
            profile["weights"].get(t, profile["default"])
            for t in vectorizer.get_feature_names_out()
        ]
    )
    weighted = normalize(matrix.multiply(weights).tocsr())
    scores = []
    for start in range(0, len(indices), 128):
        jobs, resumes = np.asarray(indices[start : start + 128]).T
        values = weighted[jobs].multiply(weighted[resumes]).sum(axis=1)
        scores.extend(np.asarray(values).ravel().clip(0, 1))
    results = [Outcome(key, float(score)) for key, score in zip(eligible, scores)]
    return sorted(results, key=lambda r: (-r.score, r.application)) + failures
