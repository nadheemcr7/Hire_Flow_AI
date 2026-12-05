import math
import re
from collections import defaultdict
from statistics import mean
import numpy as np


def validate(dataset):
    for field in ("name", "version", "source", "license", "label_basis", "limitations"):
        if not isinstance(dataset.get(field), str) or not dataset[field].strip():
            raise ValueError(f"Missing dataset metadata: {field}")
    for group in ("jobs", "documents"):
        rows = dataset.get(group)
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"Empty {group}")
        seen = set()
        for row in rows:
            key = row["id"]
            if (
                not isinstance(key, str)
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", key)
                or key in seen
            ):
                raise ValueError(f"Invalid or duplicate {group} ID")
            if not isinstance(row["text"], str) or not row["text"].strip():
                raise ValueError("Empty text")
            seen.add(key)
        if group == "documents":
            document_ids = seen
    for job in dataset["jobs"]:
        relevant = job["relevant"]
        if (
            not job.get("category")
            or not isinstance(relevant, list)
            or len(set(relevant)) != len(relevant)
            or set(relevant) - document_ids
        ):
            raise ValueError("Invalid category or judgments")


def greedy(scores):
    """Finite entries are eligible, even zero/negative. Ties use row then column."""
    a = np.asarray(scores, dtype=float)
    if a.shape == (0,):
        return []
    if a.ndim != 2:
        raise ValueError("Expected rectangular two-dimensional matrix")
    rows, cols = np.where(np.isfinite(a))
    order = np.lexsort((cols, rows, -a[rows, cols]))
    used_rows, used_cols = set(), set()
    pairs = []
    for j in order:
        r, c = int(rows[j]), int(cols[j])
        if r in used_rows or c in used_cols:
            continue
        pairs.append((r, c, float(a[r, c])))
        used_rows.add(r)
        used_cols.add(c)
        if len(pairs) == min(a.shape):
            break
    return pairs


def metrics(order, relevant, k):
    if k < 1 or k > len(order):
        raise ValueError("K must be within the candidate pool")
    relevant = set(relevant)
    flags = [item in relevant for item in order]
    hits = sum(flags[:k])
    dcg = sum(1 / math.log2(i + 2) for i, hit in enumerate(flags[:k]) if hit)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(k, len(relevant))))
    first = next((i + 1 for i, hit in enumerate(flags) if hit), None)
    return {
        "precision": hits / k,
        "recall": hits / len(relevant) if relevant else None,
        "ndcg": dcg / ideal if ideal else None,
        "mrr": 1 / first if first else None,
    }


def aggregate(rows):
    def average(items):
        out = {}
        for metric in items[0]["metrics"]:
            values = [
                r["metrics"][metric] for r in items if r["metrics"][metric] is not None
            ]
            out[metric] = mean(values) if values else None
        return out

    groups = defaultdict(list)
    for row in rows:
        groups[row["category"]].append(row)
    return average(rows), {group: average(items) for group, items in groups.items()}


def paired_cluster_interval(differences, clusters, repeats=1000):
    """Percentile interval for mean per-query delta, resampling employers together."""
    groups = defaultdict(list)
    for delta, cluster in zip(differences, clusters, strict=True):
        groups[cluster].append(delta)
    if len(groups) < 2:
        return None
    sums = np.array([sum(values) for values in groups.values()])
    sizes = np.array([len(values) for values in groups.values()])
    rng = np.random.default_rng(0)
    sample = rng.integers(0, len(groups), size=(repeats, len(groups)))
    means = sums[sample].sum(axis=1) / sizes[sample].sum(axis=1)
    return {
        "mean": float(np.mean(differences)),
        "percentile_95": np.quantile(means, [0.025, 0.975]).tolist(),
        "clusters": len(groups),
        "resamples": repeats,
        "seed": 0,
    }
