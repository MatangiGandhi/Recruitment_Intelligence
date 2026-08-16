from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from services.excel_import_service import ExcelImportError, import_excel_file


class Command(BaseCommand):
    help = "Import/seed recruitment data from the source Excel file (database/seed_data/Website_data.xlsx by default)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file", type=str, default=None,
            help="Path to the Excel file. Defaults to settings.EXCEL_SEED_FILE.",
        )

    def handle(self, *args, **options):
        filepath = Path(options["file"]) if options["file"] else settings.EXCEL_SEED_FILE
        if not Path(filepath).exists():
            raise CommandError(
                f"Excel file not found at: {filepath}\n"
                f"Place your Excel file there, or pass --file <path>."
            )

        self.stdout.write(f"Importing recruitment data from: {filepath}")
        try:
            result = import_excel_file(filepath)
        except ExcelImportError as exc:
            raise CommandError(str(exc))

        self.stdout.write(self.style.SUCCESS("Import complete."))
        self.stdout.write(f"  Rows processed:            {result.rows_processed}")
        self.stdout.write(f"  Candidates created:        {result.candidates_created}")
        self.stdout.write(f"  Candidates updated:        {result.candidates_updated}")
        self.stdout.write(f"  Candidates skipped:        {result.candidates_skipped}")
        self.stdout.write(f"  Freelancer HRs created:    {result.freelancers_created}")
        self.stdout.write(f"  Client companies created:  {result.clients_created}")
        self.stdout.write(f"  Job roles created:         {result.roles_created}")

        if result.errors:
            self.stdout.write(self.style.WARNING(f"  {len(result.errors)} row error(s):"))
            for err in result.errors[:20]:
                self.stdout.write(f"    - {err}")

        from apps.activitylog.utils import log_activity
        log_activity(
            None, "IMPORT", None,
            f"Excel seed import: {result.candidates_created} created, {result.candidates_updated} updated, "
            f"{len(result.errors)} error(s).",
        )
