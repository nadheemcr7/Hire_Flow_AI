import json
import re
from pathlib import Path
from functools import wraps
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


def researcher(view):
    @wraps(view)
    @never_cache
    @require_GET
    def checked(request, *args, **kwargs):
        if not request.user.is_active or not request.user.is_superuser:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return checked


@researcher
def history(request):
    root = Path(settings.RESEARCH_RUN_ROOT)
    rows = []
    for path in root.glob("*/summary.json"):
        if re.fullmatch("[a-f0-9]{32}", path.parent.name):
            rows.append(json.loads(path.read_text()))
    rows.sort(key=lambda row: row["created"], reverse=True)
    return render(
        request,
        "research/history.html",
        {"runs": Paginator(rows, 20).get_page(request.GET.get("page"))},
    )


def artifact(run_id, filename):
    if not re.fullmatch("[a-f0-9]{32}", run_id):
        raise Http404
    path = Path(settings.RESEARCH_RUN_ROOT) / run_id / filename
    if not path.is_file():
        raise Http404
    return path


@researcher
def detail(request, run_id):
    report = json.loads(artifact(run_id, "report.json").read_text())
    method = request.GET.get("method", next(iter(report["methods"])))
    if method not in report["methods"]:
        raise Http404
    rows = report["methods"][method].get("queries", [])
    return render(
        request,
        "research/detail.html",
        {
            "report": report,
            "method": method,
            "page": Paginator(rows, 20).get_page(request.GET.get("page")),
        },
    )


@researcher
def export(request, run_id, kind):
    names = {"json": "report.json", "csv": "ranking.csv"}
    if kind not in names:
        raise Http404
    return FileResponse(
        artifact(run_id, names[kind]).open("rb"),
        as_attachment=True,
        filename=run_id + "-" + names[kind],
    )
