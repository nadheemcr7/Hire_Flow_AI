"""Run fixed retrieval methods and export an immutable experiment directory."""

import argparse
import csv
import hashlib
import json
import os
import platform
import tempfile
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import numpy as np
from scipy.optimize import linear_sum_assignment
from baseline.engine import configuration
from .evaluation import aggregate, greedy, metrics, validate, paired_cluster_interval
from .methods import MODEL, REVISION, keyword, tfidf, transformer

STORE = Path(__file__).resolve().parents[2] / "research-runs"


def evaluate(path, k, include_model=True, allow_download=False):
    raw = path.read_bytes()
    dataset = json.loads(raw)
    validate(dataset)
    jobs = sorted(dataset["jobs"], key=lambda x: x["id"])
    docs = sorted(dataset["documents"], key=lambda x: x["id"])
    if not 1 <= k <= len(docs):
        raise ValueError("K must be within the candidate pool")
    texts = [x["text"] for x in jobs]
    pool = [x["text"] for x in docs]
    report = {
        "id": uuid4().hex,
        "created": datetime.now(timezone.utc).isoformat(),
        "protocol": "retrieval-v1",
        "dataset": {
            key: dataset[key]
            for key in (
                "name",
                "version",
                "license",
                "source",
                "label_basis",
                "limitations",
            )
        },
        "sha256": hashlib.sha256(raw).hexdigest(),
        "k": k,
        "jobs": len(jobs),
        "documents": len(docs),
        "python": platform.python_version(),
        "seed": 0,
        "methods": {},
    }
    report["implementation_sha256"] = hashlib.sha256(
        b"".join(
            p.read_bytes()
            for p in [
                Path(__file__),
                Path(__file__).with_name("evaluation.py"),
                Path(__file__).with_name("methods.py"),
                Path(__file__).parents[1] / "baseline" / "engine.py",
            ]
        )
    ).hexdigest()
    methods = {
        "keyword": lambda: keyword(texts, pool),
        "tfidf": lambda: tfidf(texts, pool, "uniform"),
        "weighted": lambda: tfidf(texts, pool, "general-it"),
    }
    if include_model:
        methods["minilm"] = lambda: transformer(
            texts, pool, allow_download=allow_download
        )
    for name, score in methods.items():
        config = {
            "fit": "unique normalized candidate documents",
            "baseline": configuration("uniform" if name == "tfidf" else "general-it"),
        }
        if name == "keyword":
            config = {
                "overlap": "unique matching tokens divided by unique query tokens",
                "preprocessing": configuration(),
            }
        if name == "minilm":
            config = {
                "model": MODEL,
                "revision": REVISION,
                "device": "cpu",
                "batch_size": 8,
                "pooling": "model defaults",
                "packages": {},
            }
        start = perf_counter()
        try:
            if name == "minilm":
                import torch

                torch.manual_seed(0)
                torch.set_num_threads(2)
                config["packages"] = {
                    pkg: version(pkg)
                    for pkg in (
                        "torch",
                        "transformers",
                        "sentence-transformers",
                        "tokenizers",
                    )
                }
            matrix = score()
        except (ImportError, OSError, RuntimeError) as exc:
            if name != "minilm":
                raise
            report["methods"][name] = {
                "status": "unavailable",
                "error": type(exc).__name__,
                "config": config,
                "seconds": perf_counter() - start,
            }
            continue
        elapsed = perf_counter() - start
        if matrix.shape != (len(jobs), len(docs)) or not np.isfinite(matrix).all():
            raise ValueError("Invalid score matrix")
        per_job = []
        for i, job in enumerate(jobs):
            order = np.argsort(-matrix[i], kind="stable")
            ranked = [
                {
                    "document": docs[c]["id"],
                    "score": float(matrix[i, c]),
                    "relevant": docs[c]["id"] in job["relevant"],
                }
                for c in order
            ]
            per_job.append(
                {
                    "job": job["id"],
                    "category": job["category"],
                    "ranking": ranked,
                    "metrics": metrics(
                        [r["document"] for r in ranked], job["relevant"], k
                    ),
                }
            )
        macro, categories = aggregate(per_job)
        assignments = [
            {
                "job": jobs[r]["id"],
                "document": docs[c]["id"],
                "score": value,
                "relevant": docs[c]["id"] in jobs[r]["relevant"],
            }
            for r, c, value in greedy(matrix)
        ]
        report["methods"][name] = {
            "status": "complete",
            "config": config,
            "seconds": elapsed,
            "macro": macro,
            "categories": categories,
            "queries": per_job,
            "assignments": assignments,
            "assignment_total": sum(a["score"] for a in assignments),
            "assignment_relevant_fraction": sum(a["relevant"] for a in assignments)
            / len(assignments),
        }
    if all(j.get("cluster") for j in jobs):
        reference = report["methods"]["keyword"]["queries"]
        for name, method in report["methods"].items():
            if name == "keyword" or method["status"] != "complete":
                continue
            deltas = [
                r["metrics"]["precision"] - base["metrics"]["precision"]
                for r, base in zip(method["queries"], reference, strict=True)
            ]
            method["precision_delta_vs_keyword"] = paired_cluster_interval(
                deltas, [j["cluster"] for j in jobs]
            )
    diagnostic = np.array([[0.9, 0.8], [0.85, 0.1]])
    rows, cols = linear_sum_assignment(diagnostic, maximize=True)
    report["assignment_diagnostic"] = {
        "source": "controlled synthetic counterexample",
        "matrix": diagnostic.tolist(),
        "greedy": greedy(diagnostic),
        "optimal_total": float(diagnostic[rows, cols].sum()),
        "optimal_pairs": list(zip(rows.tolist(), cols.tolist())),
    }
    return report


def persist(report, store):
    store.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=store) as temp:
        target = Path(temp) / report["id"]
        target.mkdir(mode=0o700)
        (target / "summary.json").write_text(
            json.dumps(
                {
                    k: report[k]
                    for k in ("id", "dataset", "created", "jobs", "documents")
                }
            )
        )
        (target / "report.json").write_text(
            json.dumps(report, indent=2, allow_nan=False) + "\n"
        )
        with (target / "ranking.csv").open("w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["method", "job", "rank", "document", "score", "relevant"])
            for name, method in report["methods"].items():
                for row in method.get("queries", []):
                    for pos, hit in enumerate(row["ranking"], 1):
                        writer.writerow(
                            [
                                name,
                                row["job"],
                                pos,
                                hit["document"],
                                hit["score"],
                                hit["relevant"],
                            ]
                        )
        os.rename(target, store / report["id"])
    return store / report["id"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--output", type=Path, default=STORE)
    parser.add_argument("--lexical-only", action="store_true")
    parser.add_argument("--allow-model-download", action="store_true")
    args = parser.parse_args()
    report = evaluate(
        args.dataset, args.k, not args.lexical_only, args.allow_model_download
    )
    print(persist(report, args.output))
    for name, method in report["methods"].items():
        print(name, method["status"], method.get("macro"), round(method["seconds"], 3))
    if any(m["status"] != "complete" for m in report["methods"].values()):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
