from django.conf import settings
from django.db import models

from apps.candidates.models import Candidate


class Interview(models.Model):
    """Interview coordination record. Not present in the source Excel dataset —
    a forward-looking workflow feature for interviews scheduled going forward."""

    class Mode(models.TextChoices):
        ONLINE = "ONLINE", "Online"
        OFFLINE = "OFFLINE", "Offline / In-Person"
        PHONE = "PHONE", "Phone"

    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        RESCHEDULED = "RESCHEDULED", "Rescheduled"

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="interviews")
    scheduled_at = models.DateTimeField()
    interviewer_name = models.CharField(max_length=150, blank=True)
    mode = models.CharField(max_length=20, choices=Mode.choices, default=Mode.ONLINE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    feedback = models.TextField(blank=True)

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "workflow_interview"
        ordering = ["-scheduled_at"]

    def __str__(self):
        return f"Interview — {self.candidate.name} ({self.scheduled_at:%d %b %Y})"


class FollowUp(models.Model):
    """Follow-up / touchpoint record. Not present in the source Excel dataset —
    a forward-looking workflow feature to track candidate follow-ups."""

    class Method(models.TextChoices):
        CALL = "CALL", "Phone Call"
        EMAIL = "EMAIL", "Email"
        WHATSAPP = "WHATSAPP", "WhatsApp"
        IN_PERSON = "IN_PERSON", "In Person"

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="followups")
    follow_up_date = models.DateField()
    method = models.CharField(max_length=20, choices=Method.choices, default=Method.CALL)
    notes = models.TextField(blank=True)
    next_action_date = models.DateField(null=True, blank=True)

    contacted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "workflow_followup"
        ordering = ["-follow_up_date"]

    def __str__(self):
        return f"Follow-up — {self.candidate.name} ({self.follow_up_date})"
