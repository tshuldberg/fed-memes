from uuid import uuid4

from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError

from core.storage import build_media_path, upload_bytes


class Command(BaseCommand):
    help = "Verify configured storage backend by writing and reading a test object."

    def add_arguments(self, parser):
        parser.add_argument(
            "--prefix",
            default="tmp",
            help="Storage path prefix (default: tmp).",
        )

    def handle(self, *args, **options):
        prefix = options["prefix"].strip("/") or "tmp"
        filename = f"storage-check-{uuid4().hex}.txt"
        path = build_media_path(prefix, filename)
        payload = b"fed-memes-storage-check\n"

        try:
            public_url = upload_bytes(path, payload)
            with default_storage.open(path, "rb") as uploaded_file:
                content = uploaded_file.read()
        except Exception as exc:  # pragma: no cover - depends on external backend
            raise CommandError(f"Storage verification failed: {exc}") from exc

        if content != payload:
            raise CommandError(
                "Storage verification failed: uploaded content mismatch."
            )

        self.stdout.write(
            self.style.SUCCESS(f"Storage verification succeeded for {path}")
        )
        self.stdout.write(f"Public URL: {public_url}")
