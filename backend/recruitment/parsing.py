from pathlib import Path
from zipfile import BadZipFile, ZipFile

import docx
import pypdf
from django.utils import timezone
from rest_framework.exceptions import ValidationError


def validate_file(upload):
    suffix = Path(upload.name).suffix.lower()
    if upload.size > 5 * 1024 * 1024 or len(upload.name) > 180:
        raise ValidationError("Use a file up to 5 MiB with a shorter filename.")
    try:
        if suffix == ".pdf" and upload.read(5) == b"%PDF-":
            return suffix
        if suffix == ".docx":
            with ZipFile(upload) as archive:
                if (
                    "word/document.xml" in archive.namelist()
                    and sum(item.file_size for item in archive.infolist())
                    <= 20 * 1024 * 1024
                ):
                    return suffix
    except BadZipFile:
        pass
    finally:
        upload.seek(0)
    raise ValidationError("Select a valid PDF or DOCX resume.")


def extract(version):
    try:
        with version.file.open("rb") as stream:
            if version.filename.lower().endswith(".pdf"):
                version.extractor = "pypdf " + pypdf.__version__
                reader = pypdf.PdfReader(stream)
                if reader.is_encrypted or len(reader.pages) > 100:
                    raise ValueError()
                content = "\n".join(page.extract_text() or "" for page in reader.pages)
            else:
                version.extractor = "python-docx " + docx.__version__
                document = docx.Document(stream)
                lines = [p.text for p in document.paragraphs]
                lines.extend(
                    cell.text
                    for t in document.tables
                    for row in t.rows
                    for cell in row.cells
                )
                content = "\n".join(lines)
        version.text = content.replace("\x00", "").strip()
        if not version.text or len(version.text) > 500000:
            raise ValueError()
        version.status = "ready"
    except Exception:
        version.text = ""
        version.status = "failed"
        version.error = (
            "Unable to extract readable text. Upload a text-based, unencrypted resume."
        )
    version.processed = timezone.now()
    version.save()
