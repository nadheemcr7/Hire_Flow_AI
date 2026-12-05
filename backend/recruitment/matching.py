"""Snapshot submission IDs before queueing. Publish result rows atomically."""

import hashlib
import json
from datetime import timedelta
from pathlib import Path

from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from baseline.engine import Pair, configuration, rank
from .models import Application, MatchingRun, MatchingResult


def enqueue(job, user, profile):
    config = configuration(profile)
    members = list(
        Application.objects.filter(job=job)
        .order_by("id")
        .values_list("id", "revision_id", "version_id")
    )
    if not members:
        raise ValidationError("This vacancy has no submitted applications.")
    signature = hashlib.sha256(
        json.dumps([job.pk, config, members], sort_keys=True).encode()
    ).hexdigest()
    run, created = MatchingRun.objects.get_or_create(
        signature=signature,
        defaults={"job": job, "creator": user, "configuration": config},
    )
    if created:
        MatchingResult.objects.bulk_create(
            [
                MatchingResult(run=run, application_id=a, revision_id=j, version_id=v)
                for a, j, v in members
            ]
        )
    elif run.status == "failed" and run.attempts < 3:
        MatchingRun.objects.filter(pk=run.pk, status="failed").update(
            status="queued", error="", finished=None
        )
        run.refresh_from_db()
    return run


def job_text(snapshot):
    if not snapshot.get("description", "").strip():
        return ""
    return "\n".join(
        [
            snapshot.get("title", ""),
            snapshot["description"],
            snapshot.get("experience", ""),
            snapshot.get("education", ""),
            *(r["text"] for r in snapshot.get("requirements", [])),
        ]
    )


def process_one():
    stale = timezone.now() - timedelta(minutes=20)
    with transaction.atomic():
        run = (
            MatchingRun.objects.select_for_update(
                skip_locked=connection.features.has_select_for_update_skip_locked
            )
            .filter(Q(status="queued") | Q(status="running", started__lt=stale))
            .order_by("id")
            .first()
        )
        if not run:
            return False
        if run.attempts >= 3:
            run.status, run.error, run.finished = (
                "failed",
                "Worker retry limit reached.",
                timezone.now(),
            )
            run.save()
            return True
        run.status, run.started = "running", timezone.now()
        run.attempts += 1
        run.save()
    claim = MatchingRun.objects.filter(
        pk=run.pk, attempts=run.attempts, status="running"
    )
    try:
        config = run.configuration
        if (
            config["packages"] != configuration()["packages"]
            or config["implementation"] != configuration()["implementation"]
        ):
            raise ValueError("Incompatible baseline environment")
        rows = list(
            run.results.select_related("revision", "version").order_by("application_id")
        )
        pairs = []
        for row in rows:
            ver = row.version
            usable = ver.status == "ready" and Path(ver.filename).suffix.lower() in {
                ".pdf",
                ".docx",
            }
            pairs.append(
                Pair(
                    row.application_id,
                    job_text(row.revision.snapshot),
                    ver.text,
                    "" if usable else "Resume extraction unavailable.",
                )
            )
        outcomes = rank(pairs, config)
        by_id = {r.application_id: r for r in rows}
        for position, outcome in enumerate(outcomes, 1):
            row = by_id[outcome.application]
            row.score, row.error = outcome.score, outcome.error
            row.rank = position if outcome.score is not None else None
        with transaction.atomic():
            if claim.select_for_update().first():
                MatchingResult.objects.bulk_update(
                    rows, ["score", "error", "rank"], batch_size=250
                )
                claim.update(status="completed", finished=timezone.now())
    except Exception:
        claim.update(
            status="failed",
            error="Matching failed. Check the worker environment and retry.",
            finished=timezone.now(),
        )
    return True
