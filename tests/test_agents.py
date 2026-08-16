from django.test import TestCase

from agents.registry import AGENT_REGISTRY
from apps.accounts.models import User
from apps.agents.models import AgentExecutionLog
from apps.agents.services import approve_agent_log, reject_agent_log
from apps.candidates.models import Candidate
from apps.clients.models import ClientCompany
from apps.freelancers.models import FreelancerHR
from apps.jobs.models import JobRole
from apps.placements.models import Placement
from apps.workflow.models import Interview


class AgentServiceTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="agent_admin", password="StrongPass123!", role=User.Role.ADMIN)
        self.role = JobRole.objects.create(title="Accountant")
        self.client_company = ClientCompany.objects.create(name="Acme Corp")
        self.candidate = Candidate.objects.create(name="Agent Test Candidate", job_role=self.role)

    def test_analytics_dashboard_agent_runs_successfully(self):
        log = AGENT_REGISTRY["ANALYTICS_DASHBOARD"].run(triggered_by=self.admin)
        self.assertEqual(log.status, AgentExecutionLog.Status.SUCCESS)
        self.assertIn("candidates on file", log.output_summary)

    def test_resume_parsing_agent_requires_candidate(self):
        log = AGENT_REGISTRY["RESUME_PARSING"].run(triggered_by=self.admin, candidate=None)
        self.assertEqual(log.status, AgentExecutionLog.Status.FAILED)

    def test_resume_parsing_agent_updates_cv_status(self):
        log = AGENT_REGISTRY["RESUME_PARSING"].run(triggered_by=self.admin, candidate=self.candidate)
        self.assertEqual(log.status, AgentExecutionLog.Status.SUCCESS)
        self.candidate.refresh_from_db()
        self.assertEqual(self.candidate.cv_status, Candidate.CVStatus.REVIEWED)

    def test_resume_collection_agent_creates_candidate(self):
        before = Candidate.objects.count()
        log = AGENT_REGISTRY["RESUME_COLLECTION"].run(triggered_by=self.admin)
        self.assertEqual(log.status, AgentExecutionLog.Status.SUCCESS)
        self.assertEqual(Candidate.objects.count(), before + 1)
        self.assertEqual(log.candidate.source, Candidate.Source.GOOGLE_FORM)

    def test_freelancer_management_agent_requires_approval_and_applies_on_approve(self):
        freelancer = FreelancerHR.objects.create(name="Low Workload FL")
        log = AGENT_REGISTRY["FREELANCER_MANAGEMENT"].run(triggered_by=self.admin, candidate=self.candidate)
        self.assertEqual(log.status, AgentExecutionLog.Status.PENDING_APPROVAL)
        self.candidate.refresh_from_db()
        self.assertIsNone(self.candidate.freelancer_hr)  # not applied yet

        approve_agent_log(log, self.admin)
        self.candidate.refresh_from_db()
        self.assertIsNotNone(self.candidate.freelancer_hr)

    def test_interview_coordination_agent_requires_approval_and_creates_interview_on_approve(self):
        log = AGENT_REGISTRY["INTERVIEW_COORDINATION"].run(triggered_by=self.admin, candidate=self.candidate)
        self.assertEqual(log.status, AgentExecutionLog.Status.PENDING_APPROVAL)
        self.assertEqual(Interview.objects.filter(candidate=self.candidate).count(), 0)

        approve_agent_log(log, self.admin)
        self.assertEqual(Interview.objects.filter(candidate=self.candidate).count(), 1)

    def test_reject_agent_log_does_not_apply_changes(self):
        log = AGENT_REGISTRY["INTERVIEW_COORDINATION"].run(triggered_by=self.admin, candidate=self.candidate)
        reject_agent_log(log, self.admin)
        log.refresh_from_db()
        self.assertEqual(log.status, AgentExecutionLog.Status.REJECTED)
        self.assertEqual(Interview.objects.filter(candidate=self.candidate).count(), 0)

    def test_notification_followup_agent_notifies_admins_without_error(self):
        self.candidate.placement.status = Placement.Status.IN_PROCESS
        self.candidate.placement.save()
        log = AGENT_REGISTRY["NOTIFICATION_FOLLOWUP"].run(triggered_by=self.admin)
        self.assertEqual(log.status, AgentExecutionLog.Status.SUCCESS)

    def test_reporting_agent_runs_for_each_report_type(self):
        for report_type in ("Candidate", "Recruitment", "Placement", "Freelancer", "Client", "Financial"):
            log = AGENT_REGISTRY["REPORTING"].run(triggered_by=self.admin, report_type=report_type)
            self.assertEqual(log.status, AgentExecutionLog.Status.SUCCESS)
