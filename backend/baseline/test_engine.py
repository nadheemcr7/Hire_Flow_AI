import math
import pytest
from baseline.engine import Pair, configuration, preprocess, rank


def test_tokens():
    config = configuration()
    assert preprocess("Ｃ++ C# .NET Node.js REST API PostgreSQL", config) == [
        "c++",
        "c#",
        ".net",
        "node.js",
        "rest",
        "api",
        "postgresql",
    ]
    assert preprocess("the cars\n  the  cars ", config) == ["car"]
    assert preprocess("developing", configuration(stemming=True)) == ["develop"]


def test_cosine_hand_calculation():
    # In the three unique documents both terms appear twice, so IDFs cancel.
    pairs = [Pair(1, "python project", "python"), Pair(2, "python project", "project")]
    neutral = rank(pairs, configuration("uniform"))
    assert [x.score for x in neutral] == pytest.approx([1 / math.sqrt(2)] * 2)
    weighted = rank(pairs, configuration())
    assert [x.score for x in weighted] == pytest.approx(
        [1 / math.sqrt(1.0625), 0.25 / math.sqrt(1.0625)]
    )
    assert weighted == rank(list(reversed(pairs)), configuration())


def test_duplicates_empty_and_disjoint():
    pairs = [
        Pair(7, "sql", "sql"),
        Pair(3, "sql", "sql"),
        Pair(5, "sql", "poetry"),
        Pair(1, "sql", "the"),
        Pair(2, "", "python"),
        Pair(8, "sql", "x" * 500001),
    ]
    values = rank(pairs, configuration())
    assert [(x.application, x.score) for x in values] == [
        (3, 1),
        (7, 1),
        (5, 0),
        (1, None),
        (2, None),
        (8, None),
    ]
    assert all(x.error for x in values[3:])
    assert not rank([], configuration())
