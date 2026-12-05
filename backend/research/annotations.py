"""Export a blinded pair list or import a complete, adjudicated binary judgment file."""

import argparse
import csv
import hashlib
import json
import random
from pathlib import Path
from .evaluation import validate

FIELDS = [
    "dataset_sha256",
    "job_id",
    "document_id",
    "reviewer_id",
    "judgment",
    "rationale",
]


def write_template(dataset_path, output):
    data = json.loads(dataset_path.read_bytes())
    validate(data)
    digest = hashlib.sha256(dataset_path.read_bytes()).hexdigest()
    pairs = [(j["id"], d["id"]) for j in data["jobs"] for d in data["documents"]]
    random.Random(0).shuffle(pairs)
    with output.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        writer.writerows([digest, j, d, "", "", ""] for j, d in pairs)


def import_labels(dataset_path, labels):
    raw = dataset_path.read_bytes()
    data = json.loads(raw)
    validate(data)
    digest = hashlib.sha256(raw).hexdigest()
    expected = {(j["id"], d["id"]) for j in data["jobs"] for d in data["documents"]}
    seen = {}
    with labels.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected annotation schema")
        for row in reader:
            pair = (row["job_id"], row["document_id"])
            if (
                row["dataset_sha256"] != digest
                or pair not in expected
                or pair in seen
                or row["judgment"] not in ("0", "1")
                or not row["reviewer_id"].strip()
                or not row["rationale"].strip()
            ):
                raise ValueError("Incomplete, duplicate or invalid judgment")
            seen[pair] = int(row["judgment"])
    if set(seen) != expected:
        raise ValueError("Adjudicate every pair in this evaluation pool")
    for job in data["jobs"]:
        job["relevant"] = [
            d["id"] for d in data["documents"] if seen[job["id"], d["id"]]
        ]
    annotation_hash = hashlib.sha256(labels.read_bytes()).hexdigest()
    data.update(
        version=data["version"] + "-human-" + annotation_hash[:12],
        label_basis="Adjudicated human binary relevance",
        annotation_sha256=annotation_hash,
        parent_sha256=digest,
        limitations="Judgments reflect the chosen pool, rubric and reviewers. Missing evidence may affect relevance.",
    )
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--adjudicated", type=Path)
    args = parser.parse_args()
    if args.adjudicated:
        labeled = import_labels(args.dataset, args.adjudicated)
        with args.output.open("x") as stream:
            json.dump(labeled, stream, sort_keys=True)
    else:
        write_template(args.dataset, args.output)
