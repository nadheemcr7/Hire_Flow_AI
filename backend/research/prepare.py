"""Prepare the two-domain evaluation from pinned public downloads; raw files stay local."""

import argparse
import csv
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile

JOBS_SHA = "ae7eebe01d1dce8a10cac1ebbe23adcfe00647f917e8e64408d5a176da61ba77"
RESUMES_SHA = "5c07cb96644e62c1e91e0f7c74118eb63a6a742b0c84f96c76beb2b8688a2ff1"
CATEGORIES = ("Data Science", "Hadoop")


def clean(text):
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\S+@\S+|https?://\S+", " ", text)
    return " ".join(text.split())


def prepare(folder, keep_duplicates=False):
    for name, digest in [("jobs.zip", JOBS_SHA), ("resumes.csv", RESUMES_SHA)]:
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Input hash mismatch for {name}")
    with ZipFile(folder / "jobs.zip") as archive:
        raw_jobs = list(
            csv.DictReader(
                io.TextIOWrapper(
                    archive.open("Cleaned_DS_Jobs.csv"), encoding="utf-8-sig"
                )
            )
        )
    with (folder / "resumes.csv").open(encoding="utf-8-sig") as stream:
        raw_docs = list(csv.DictReader(stream))
    docs = []
    labels = {}
    seen = set()
    for i, row in enumerate(raw_docs, 1):
        category = row["Category"]
        text = clean(row["Resume"])
        if (
            category not in CATEGORIES
            or not text
            or (not keep_duplicates and text.casefold() in seen)
        ):
            continue
        seen.add(text.casefold())
        key = f"r{i:04}"
        docs.append({"id": key, "text": text})
        labels[key] = category
    jobs = []
    seen.clear()
    for i, row in enumerate(raw_jobs, 1):
        title = row["Job Title"].strip().casefold()
        description = clean(row["Job Description"])
        if not description or description.casefold() in seen:
            continue
        if title == "data engineer" and re.search(r"\bhadoop\b", description, re.I):
            category = "Hadoop"
        elif title == "data scientist":
            category = "Data Science"
        else:
            continue
        seen.add(description.casefold())
        jobs.append(
            {
                "id": f"j{i:04}",
                "category": category,
                "text": description,
                "cluster": hashlib.sha256(
                    clean(row["Company Name"]).casefold().encode()
                ).hexdigest()[:16],
                "relevant": [k for k, v in labels.items() if v == category],
            }
        )
    return {
        "name": "Glassdoor and two resume domains",
        "version": "1-" + ("all82" if keep_duplicates else "deduplicated"),
        "source": "Kaggle rashikrahmanpritom Glassdoor v1 and brackozi/Resume dcac2bd6",
        "license": "Jobs publisher: CC0. Resume mirror card: MIT. Raw texts local only.",
        "label_basis": "Category proxy from original resume category and predeclared query-title rule",
        "limitations": "No recruiter judgments. Data engineer mentioning Hadoop is a proxy. MiniLM truncates long inputs. Job mix is imbalanced.",
        "jobs": jobs,
        "documents": docs,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--keep-duplicates", action="store_true")
    args = p.parse_args()
    data = prepare(args.folder, args.keep_duplicates)
    path = args.folder / (data["version"] + ".json")
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True) + "\n")
    print(path, len(data["jobs"]), "jobs", len(data["documents"]), "documents")
