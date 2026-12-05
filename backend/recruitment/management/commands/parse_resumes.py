import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections, connection, transaction

from recruitment.matching import process_one
from recruitment.models import Version
from recruitment.parsing import extract


class Command(BaseCommand):
    help = (
        "Process queued resume versions. Interrupted transactions return to the queue."
    )

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true")

    def handle(self, *args, **options):
        while True:
            close_old_connections()
            with transaction.atomic():
                row = (
                    Version.objects.select_for_update(
                        skip_locked=connection.features.has_select_for_update_skip_locked
                    )
                    .filter(status="queued")
                    .order_by("id")
                    .first()
                )
                if row:
                    extract(row)
            matched = process_one()
            if options["once"]:
                return
            if not row and not matched:
                time.sleep(2)
