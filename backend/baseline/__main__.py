"""Replay a local JSON corpus, printing the configuration and measured results."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .engine import Pair, configuration, rank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    args = parser.parse_args()
    sample = json.loads(args.corpus.read_text())
    config = configuration(sample["profile"], sample["stemming"])
    results = rank([Pair(**item) for item in sample["pairs"]], config)
    print(
        json.dumps(
            {"configuration": config, "results": [asdict(r) for r in results]}, indent=2
        )
    )


if __name__ == "__main__":
    main()
