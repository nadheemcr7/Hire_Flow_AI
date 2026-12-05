from unittest.mock import patch

import pytest
from django.utils import timezone
from datetime import timedelta

from .matching import process_one
from .models import MatchingRun, MatchingResult, Version
from .tests import actor, post, upload, ROOT

pytestmark = pytest.mark.django_db(transaction=True)


def test_matching_manifest_retry_and_permissions():
    owner = actor("hiring", "recruiter")
    other = actor("outside", "recruiter")
    reader = actor("reader", "recruiter")
    person = actor("person", "candidate")
    second = actor("second", "candidate")
    org = post(owner, "organizations", {"name": "A"})["id"]
    post(other, "organizations", {"name": "B"})
    post(
        owner,
        f"organizations/{org}/team",
        {"username": "reader", "role": "reviewer"},
        200,
    )
    job = post(
        owner, "jobs", {"organization": org, "title": "Python", "description": "Python"}
    )["id"]
    post(owner, f"jobs/{job}/transition", {"status": "published"}, 200)
    body = {"job": job}
    post(owner, "matching-runs", body, 400)
    version = upload(person, "Python")
    app = post(person, "applications", {"job": job, "version": version.pk})
    upload(person, "Illustration")
    owner.patch(
        ROOT + f"jobs/{job}/", {"title": "Rust", "description": "Rust"}, format="json"
    )
    v2 = upload(second, "Rust")
    post(second, "applications", {"job": job, "version": v2.pk})
    post(other, "matching-runs", body, 404)
    post(person, "matching-runs", body, 403)
    post(reader, "matching-runs", body, 403)
    run = post(owner, "matching-runs", body, 202)
    assert run["status"] == "queued" and run["total"] == 2
    assert post(owner, "matching-runs", body, 202)["id"] == run["id"]
    path = ROOT + f"matching-runs/{run['id']}/"
    assert other.get(path).status_code == 404 and person.get(path).status_code == 403
    assert reader.get(path).status_code == 200
    with patch("recruitment.matching.rank", side_effect=RuntimeError):
        assert process_one()
    assert owner.get(path).data["status"] == "failed"
    assert post(owner, "matching-runs", body, 202)["id"] == run["id"]
    assert process_one() and not process_one()
    assert post(owner, "matching-runs", body, 200)["status"] == "completed"
    results = owner.get(ROOT + "matching-results/", {"run": run["id"]}).data["results"]
    assert [r["score"] for r in results] == [1, 1]
    assert (
        results[0]["application"] == app["id"] and results[0]["version"] == version.pk
    )
    assert results[0]["revision"] != results[1]["revision"]
    assert other.get(ROOT + f"matching-results/{results[0]['id']}/").status_code == 404
    assert person.get(ROOT + "matching-results/").status_code == 403
    assert (
        owner.get(
            ROOT + "matching-results/", {"run": run["id"], "limit": 1, "page": 2}
        ).data["results"][0]["rank"]
        == 2
    )
    Version.objects.filter(pk=v2.pk).update(status="failed")
    second_run = post(owner, "matching-runs", dict(body, profile="uniform"), 202)
    MatchingRun.objects.filter(pk=second_run["id"]).update(
        status="running", started=timezone.now() - timedelta(hours=1), attempts=1
    )
    assert process_one()
    failed = MatchingResult.objects.get(run_id=second_run["id"], version=v2)
    assert failed.error and failed.score is None and failed.rank is None
    assert MatchingResult.objects.get(run_id=run["id"], version=v2).score == 1
