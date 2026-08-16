from datetime import date
from decimal import Decimal

from django.test import TestCase

from apps.candidates.models import Candidate
from apps.clients.models import ClientCompany
from apps.freelancers.models import FreelancerHR
from apps.jobs.models import JobRole
from apps.placements.models import FinancialTransaction, Placement


class CoreModelTests(TestCase):
    def setUp(self):
        self.freelancer = FreelancerHR.objects.create(name="Test Freelancer")
        self.client_company = ClientCompany.objects.create(name="Test Client Co")
        self.job_role = JobRole.objects.create(title="Test Role")

    def test_candidate_creation_auto_creates_placement_and_financials(self):
        candidate = Candidate.objects.create(
            name="Test Candidate",
            freelancer_hr=self.freelancer,
            client_company=self.client_company,
            job_role=self.job_role,
            date_assigned=date(2026, 7, 1),
        )
        # The post_save signal in apps.placements.signals should have fired.
        self.assertTrue(Placement.objects.filter(candidate=candidate).exists())
        self.assertTrue(FinancialTransaction.objects.filter(candidate=candidate).exists())
        self.assertEqual(candidate.placement.status, Placement.Status.IN_PROCESS)
        self.assertEqual(candidate.financials.amount_charged_to_company, 0)

    def test_candidate_str_and_placement_status_property(self):
        candidate = Candidate.objects.create(name="Jane Doe")
        self.assertEqual(str(candidate), "Jane Doe")
        self.assertEqual(candidate.placement_status, Placement.Status.IN_PROCESS)

    def test_financial_transaction_net_amount_autocalculates_when_unset(self):
        candidate = Candidate.objects.create(name="Auto Calc Candidate")
        fin = candidate.financials
        fin.amount_charged_to_company = Decimal("2500")
        fin.freelancer_remuneration = Decimal("1250")
        fin.net_amount_retained = 0
        fin.save()
        fin.refresh_from_db()
        self.assertEqual(fin.net_amount_retained, Decimal("1250"))

    def test_freelancer_hr_aggregate_properties(self):
        c1 = Candidate.objects.create(name="C1", freelancer_hr=self.freelancer)
        c2 = Candidate.objects.create(name="C2", freelancer_hr=self.freelancer)
        c1.placement.status = Placement.Status.PLACED
        c1.placement.save()

        self.assertEqual(self.freelancer.total_candidates, 2)
        self.assertEqual(self.freelancer.total_placed, 1)
        self.assertEqual(self.freelancer.placement_rate, 50.0)

    def test_client_company_unique_name(self):
        with self.assertRaises(Exception):
            ClientCompany.objects.create(name="Test Client Co")

    def test_job_role_unique_title(self):
        with self.assertRaises(Exception):
            JobRole.objects.create(title="Test Role")

    def test_candidate_deletion_cascades_placement_and_financials(self):
        candidate = Candidate.objects.create(name="To Delete")
        placement_id = candidate.placement.id
        financials_id = candidate.financials.id
        candidate.delete()
        self.assertFalse(Placement.objects.filter(id=placement_id).exists())
        self.assertFalse(FinancialTransaction.objects.filter(id=financials_id).exists())
