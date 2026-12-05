import csv
import json
import math
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pytest
from scipy.optimize import linear_sum_assignment
from accounts.models import User
from .annotations import import_labels, write_template
from .evaluation import metrics, greedy, validate
from .methods import keyword, transformer, tfidf
from .runner import evaluate, persist

FIXTURE = Path(__file__).with_name("fixture.json")


def test_greedy():
    a = np.array([[0.9, 0.8], [0.85, 0.1]])
    result = greedy(a)
    assert result == [(0, 0, 0.9), (1, 1, 0.1)]
    r, c = linear_sum_assignment(a, maximize=True)
    assert a[r, c].sum() == pytest.approx(1.65)
    assert greedy([[1, 1, 0], [1, float("nan"), -1]]) == [(0, 0, 1), (1, 2, -1)]
    assert greedy([]) == greedy([[], []]) == greedy([[float("inf")]]) == []
    with pytest.raises(ValueError):
        greedy([[1], [1, 2]])


def test_retrieval():
    assert keyword(["python python sql"], ["sql", "python sql"]).tolist() == [[0.5, 1]]
    for profile in ("general-it", "uniform"):
        assert tfidf(["python"], ["python", "painting"], profile).tolist() == [[1, 0]]
    m = metrics(["a", "b", "c"], ["b", "c"], 2)
    assert m == pytest.approx(
        {
            "precision": 0.5,
            "recall": 0.5,
            "ndcg": 1 / math.log2(3) / (1 + 1 / math.log2(3)),
            "mrr": 0.5,
        }
    )
    assert metrics(["a"], [], 1) == {
        "precision": 0,
        "recall": None,
        "ndcg": None,
        "mrr": None,
    }
    with pytest.raises(ValueError):
        metrics(["a"], [], 2)


def test_embedding_cosines():
    class Encoder:
        def encode(self, texts, **kwargs):
            assert texts == ["a", "b", "c"] and kwargs["batch_size"] == 8
            return [[2, 0], [0, 1], [1, 1]]

    result = transformer(["a", "b"], ["c", "a"], Encoder())
    np.testing.assert_allclose(result, [[2**-0.5, 1], [2**-0.5, 0]])


def test_repeat_and_failure(tmp_path):
    a = evaluate(FIXTURE, 2, False)
    b = evaluate(FIXTURE, 2, False)
    for method in a["methods"]:
        assert a["methods"][method]["queries"] == b["methods"][method]["queries"]
    assert a["sha256"] == b["sha256"]
    path = persist(a, tmp_path)
    assert json.loads((path / "report.json").read_text()) == json.loads(json.dumps(a))
    assert len((path / "ranking.csv").read_text().splitlines()) == 25
    with patch("research.runner.transformer", side_effect=OSError):
        # The optional backend may itself be absent in fast offline environments.
        assert evaluate(FIXTURE, 2)["methods"]["minilm"]["status"] == "unavailable"


def test_labels(tmp_path):
    data = json.loads(FIXTURE.read_text())
    data["documents"].append(data["documents"][0])
    with pytest.raises(ValueError):
        validate(data)
    ratings = tmp_path / "ratings.csv"
    write_template(FIXTURE, ratings)
    with pytest.raises(ValueError):
        import_labels(FIXTURE, ratings)
    with ratings.open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r.update(reviewer_id="unit-test", rationale="Synthetic test only", judgment="0")
    with ratings.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    assert not any(j["relevant"] for j in import_labels(FIXTURE, ratings)["jobs"])


@pytest.mark.django_db
def test_report_access(client, tmp_path, settings):
    settings.RESEARCH_RUN_ROOT = tmp_path
    report = evaluate(FIXTURE, 2, False)
    persist(report, tmp_path)
    root = "/research/" + report["id"] + "/"
    assert client.get(root).status_code == 403
    user = User.objects.create_user("staff", is_staff=True)
    client.force_login(user)
    assert (
        client.get("/research/").status_code
        == client.get(root + "export/csv/").status_code
        == 403
    )
    user.is_superuser = True
    user.save()
    assert client.get("/research/").status_code == 200
    assert client.get(root).status_code == 200
    assert client.get(root + "export/json/").status_code == 200
    assert client.get(root, {"method": "unknown"}).status_code == 404


def test_cluster_interval():
    from .evaluation import paired_cluster_interval
    result=paired_cluster_interval([.5,.5,.5],["a","a","b"])
    assert result["clusters"]==2 and result["percentile_95"]==[.5,.5]


@pytest.mark.skipif(__import__("os").environ.get("HIREFLOW_TEST_MINILM")!="1",reason="Explicit cached-model test")
def test_real_pinned_encoder():
    matrix=transformer(["Python SQL"],["Python SQL","typography and illustration"])
    assert matrix.shape==(1,2) and matrix[0,0]==pytest.approx(1,abs=1e-5)
    assert matrix[0,0]>matrix[0,1]
