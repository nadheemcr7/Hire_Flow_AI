from io import BytesIO

import pytest
from accounts.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from docx import Document
from rest_framework.test import APIClient

from .models import Application, Version

pytestmark = pytest.mark.django_db
ROOT = "/api/v1/"


def actor(name, role):
    client = APIClient()
    client.force_login(User.objects.create_user(username=name, role=role))
    return client


def post(client, path, payload, status=201):
    response = client.post(ROOT + path + "/", payload, format="json")
    assert response.status_code == status, response.content
    return response.data


def file(text):
    doc = Document()
    doc.add_paragraph(text)
    stream = BytesIO()
    doc.save(stream)
    return SimpleUploadedFile("resume.docx", stream.getvalue())


def upload(client, text):
    response = client.post(
        ROOT + "versions/", {"label": "Career", "file": file(text)}, format="multipart"
    )
    assert response.status_code == 201, response.content
    call_command("parse_resumes", "--once")
    version = Version.objects.get(pk=response.data["id"])
    assert version.text == text and version.status == "ready"
    return version


def test_hiring_journey_and_tenant_boundaries():
    owner = actor("owner", "recruiter")
    other = actor("other", "recruiter")
    reviewer = actor("reviewer", "recruiter")
    candidate = actor("candidate", "candidate")
    stranger = actor("stranger", "candidate")
    org = post(owner, "organizations", {"name": "Company A"})["id"]
    post(other, "organizations", {"name": "Company B"})
    team = f"organizations/{org}/team"
    post(owner, team, {"username": "reviewer", "role": "reviewer"}, 200)
    post(other, team, {"username": "other", "role": "admin"}, 404)
    fields = {
        "title": "Python Developer",
        "description": "Build APIs.",
        "organization": org,
        "requirements": [{"text": "Python", "mandatory": True}],
    }
    post(reviewer, "jobs", fields, 403)
    job = post(owner, "jobs", fields)["id"]
    assert candidate.get(ROOT + f"jobs/{job}/").status_code == 404
    post(owner, f"jobs/{job}/transition", {"status": "closed"}, 400)
    post(owner, f"jobs/{job}/transition", {"status": "published"}, 200)
    post(
        candidate,
        "profile",
        {"headline": "Developer", "email": "test@example.org"},
        200,
    )
    entry = post(
        candidate, "entries", {"title": "Computer Science", "kind": "education"}
    )["id"]
    assert (
        stranger.patch(ROOT + f"entries/{entry}/", {"title": "Changed"}).status_code
        == 404
    )
    post(
        candidate,
        "entries",
        {
            "title": "Degree",
            "kind": "education",
            "start": "2025-01-01",
            "end": "2024-01-01",
        },
        400,
    )
    v1 = upload(candidate, "Python and Django")
    path = f"versions/{v1.pk}/download/"
    assert (
        owner.get(ROOT + path).status_code
        == stranger.get(ROOT + path).status_code
        == 404
    )
    fields = {"job": job, "version": v1.pk}
    post(stranger, "applications", fields, 404)
    application = post(candidate, "applications", fields)["id"]
    post(candidate, "applications", fields, 400)
    v2 = upload(candidate, "Updated experience")
    assert v2.number == 2
    assert owner.get(ROOT + path).status_code == 200
    assert owner.get(ROOT + f"versions/{v2.pk}/download/").status_code == 404
    route = f"applications/{application}"
    assert other.get(ROOT + route + "/").status_code == 404
    post(other, route + "/transition", {"stage": "Under Review"}, 404)
    post(reviewer, route + "/transition", {"stage": "Under Review"}, 403)
    post(candidate, route + "/transition", {"stage": "Shortlisted"}, 400)
    post(owner, route + "/transition", {"stage": "Hired"}, 400)
    for stage in ["Under Review", "Shortlisted"]:
        post(owner, route + "/transition", {"stage": stage}, 200)
    post(reviewer, route + "/notes", {"text": "Internal review"}, 200)
    response = candidate.get(ROOT + route + "/")
    assert response.data["stage"] == "Shortlisted" and response.data["version"] == v1.pk
    assert (
        len(response.data["events"]) == 3 and b"Internal review" not in response.content
    )
    assert candidate.get(ROOT + route + "/notes/").status_code == 403
    owner.patch(ROOT + f"jobs/{job}/", {"title": "Revised title"}, format="json")
    assert Application.objects.get().revision.snapshot["title"] == "Python Developer"
    post(candidate, route + "/transition", {"stage": "Withdrawn"}, 200)
    post(owner, route + "/transition", {"stage": "Interview"}, 400)
    post(owner, f"jobs/{job}/transition", {"status": "closed"}, 200)
    post(candidate, "applications", fields, 404)


def test_upload_failures():
    user = actor("candidate", "candidate")
    for filename in ["resume.exe", "fake.docx", "fake.pdf"]:
        response = user.post(
            ROOT + "versions/",
            {"label": "CV", "file": SimpleUploadedFile(filename, b"invalid")},
            format="multipart",
        )
        assert response.status_code == 400
    response = user.post(
        ROOT + "versions/",
        {"label": "CV", "file": SimpleUploadedFile("broken.pdf", b"%PDF-no content")},
        format="multipart",
    )
    assert response.status_code == 201
    call_command("parse_resumes", "--once")
    assert Version.objects.get().status == "failed"


def test_pdf_text_and_file_permissions():
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    writer = PdfWriter()
    page = writer.add_blank_page(width=200, height=200)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 10 100 Td (Python developer) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    content = BytesIO()
    writer.write(content)
    client = actor("pdf-owner", "candidate")
    response = client.post(
        ROOT + "versions/",
        {"label": "PDF", "file": SimpleUploadedFile("cv.pdf", content.getvalue())},
        format="multipart",
    )
    assert response.status_code == 201
    call_command("parse_resumes", "--once")
    version = Version.objects.get()
    assert version.text == "Python developer" and version.extractor.startswith("pypdf")
    assert "file" not in response.data


def test_version_and_application_database_constraints():
    from django.db import IntegrityError, transaction

    owner = actor("employer", "recruiter")
    candidate = actor("applicant", "candidate")
    org = post(owner, "organizations", {"name": "Company"})["id"]
    job = post(
        owner,
        "jobs",
        {"organization": org, "title": "Engineer", "description": "Build software"},
    )["id"]
    post(owner, f"jobs/{job}/transition", {"status": "published"}, 200)
    version = upload(candidate, "Test document")
    post(candidate, "applications", {"job": job, "version": version.id})
    row = Application.objects.get()
    with pytest.raises(IntegrityError), transaction.atomic():
        Application.objects.create(
            candidate=row.candidate, job=row.job, revision=row.revision, version=version
        )
    with pytest.raises(IntegrityError), transaction.atomic():
        Version.objects.create(resume=version.resume, number=version.number, size=0)
