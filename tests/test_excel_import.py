from django.conf import settings
from django.test import TestCase

from apps.candidates.models import Candidate
from apps.clients.models import ClientCompany
from apps.freelancers.models import FreelancerHR
from apps.jobs.models import JobRole
from apps.placements.models import FinancialTransaction, Placement
from services.excel_import_service import ExcelImportError, import_excel_file


class ExcelImportTests(TestCase):
    def test_import_seed_file_creates_expected_records(self):
        result = import_excel_file(settings.EXCEL_SEED_FILE)

        self.assertEqual(result.rows_processed, 55)
        self.assertEqual(result.candidates_created, 55)
        self.assertEqual(len(result.errors), 0)

        self.assertEqual(Candidate.objects.count(), 55)
        self.assertEqual(FreelancerHR.objects.count(), 10)
        self.assertEqual(ClientCompany.objects.count(), 14)
        self.assertEqual(JobRole.objects.count(), 10)
        self.assertEqual(Placement.objects.count(), 55)
        self.assertEqual(FinancialTransaction.objects.count(), 55)

    def test_import_is_idempotent(self):
        import_excel_file(settings.EXCEL_SEED_FILE)
        first_count = Candidate.objects.count()

        result = import_excel_file(settings.EXCEL_SEED_FILE)

        self.assertEqual(result.candidates_created, 0)
        self.assertEqual(result.candidates_updated, 55)
        self.assertEqual(Candidate.objects.count(), first_count)

    def test_import_missing_file_raises(self):
        with self.assertRaises(Exception):
            import_excel_file("/nonexistent/path/does_not_exist.xlsx")

    def test_financial_totals_match_source_relationship(self):
        import_excel_file(settings.EXCEL_SEED_FILE)
        for fin in FinancialTransaction.objects.all():
            self.assertEqual(
                fin.amount_charged_to_company - fin.freelancer_remuneration,
                fin.net_amount_retained,
            )
