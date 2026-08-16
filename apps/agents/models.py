from django.conf import settings
from django.db import models

from apps.candidates.models import Candidate


class AgentExecutionLog(models.Model):
    """Audit trail of every AI-agent run — see agents/README.md for the
    deterministic/demo-logic disclosure and the human-approval contract."""

    class AgentName(models.TextChoices):
        RESUME_COLLECTION = "RESUME_COLLECTION", "Resume Collection Agent"
        RESUME_PARSING = "RESUME_PARSING", "Resume Parsing Agent"
        CANDIDATE_MATCHING = "CANDIDATE_MATCHING", "Candidate Matching Agent"
        FREELANCER_MANAGEMENT = "FREELANCER_MANAGEMENT", "Freelancer Management Agent"
        INTERVIEW_COORDINATION = "INTERVIEW_COORDINATION", "Interview Coordination Agent"
        NOTIFICATION_FOLLOWUP = "NOTIFICATION_FOLLOWUP", "Notification & Follow-up Agent"
        ANALYTICS_DASHBOARD = "ANALYTICS_DASHBOARD", "Analytics & Dashboard Agent"
        REPORTING = "REPORTING", "Reporting Agent"

    class Status(models.TextChoices):
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"
        PENDING_APPROVAL = "PENDING_APPROVAL", "Pending Human Approval"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    agent_name = models.CharField(max_length=30, choices=AgentName.choices)
    candidate = models.ForeignKey(Candidate, on_delete=models.SET_NULL, null=True, blank=True, related_name="agent_logs")
    input_summary = models.TextField(blank=True)
    output_summary = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUCCESS)
    requires_human_approval = models.BooleanField(default=False)
    proposed_changes_json = models.TextField(blank=True, default="{}")

    triggered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "agents_agentexecutionlog"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_agent_name_display()} — {self.get_status_display()} ({self.created_at:%Y-%m-%d %H:%M})"
