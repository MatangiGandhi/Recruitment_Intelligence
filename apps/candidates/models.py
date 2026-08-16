from django.conf import settings
from django.db import models

from apps.clients.models import ClientCompany
from apps.freelancers.models import FreelancerHR
from apps.jobs.models import JobRole


class Candidate(models.Model):
    """
    One recruitment workflow record — corresponds 1:1 to a row in the
    source Excel dataset ("Recruitment Data"), extended with system/future
    fields needed for the live application (RBAC, uploads, integrations).
    """

    class CVStatus(models.TextChoices):
        RECEIVED_PENDING = "RECEIVED_PENDING", "Received - Pending"
        REVIEWED = "REVIEWED", "Reviewed"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"          # future workflow status
        REJECTED = "REJECTED", "Rejected"                    # future workflow status

    class Source(models.TextChoices):
        EXCEL_IMPORT = "EXCEL_IMPORT", "Excel Import (SIP dataset)"
        MANUAL = "MANUAL", "Manual Entry"
        GOOGLE_FORM = "GOOGLE_FORM", "Google Form Intake"

    # --- Fields sourced directly from the Excel dataset ---
    source_sr_no = models.PositiveIntegerField(
        null=True, blank=True, unique=True,
        help_text="Original 'Sr No' from the source Excel file, kept for traceability.",
    )
    name = models.CharField(max_length=150)  # Excel: "Candidate Name"
    cv_status = models.CharField(max_length=20, choices=CVStatus.choices, default=CVStatus.RECEIVED_PENDING)
    freelancer_hr = models.ForeignKey(
        FreelancerHR, on_delete=models.SET_NULL, null=True, blank=True, related_name="candidates"
    )
    client_company = models.ForeignKey(
        ClientCompany, on_delete=models.SET_NULL, null=True, blank=True, related_name="candidates"
    )
    job_role = models.ForeignKey(
        JobRole, on_delete=models.SET_NULL, null=True, blank=True, related_name="candidates"
    )
    date_assigned = models.DateField(null=True, blank=True)

    # --- System / future fields (not present in the source Excel dataset) ---
    email = models.EmailField(blank=True, help_text="Future field — not in source Excel data.")
    phone = models.CharField(max_length=20, blank=True, help_text="Future field — not in source Excel data.")
    resume_file = models.FileField(upload_to="resumes/%Y/%m/", blank=True, null=True, help_text="System field.")
    assigned_recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="assigned_candidates", limit_choices_to={"role": "RECRUITER"},
        help_text="System field — internal recruiter owning this candidate.",
    )
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.EXCEL_IMPORT)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "candidates_candidate"
        ordering = ["-date_assigned", "-id"]

    def __str__(self):
        return self.name

    @property
    def placement_status(self):
        placement = getattr(self, "placement", None)
        return placement.status if placement else None

    @property
    def placement_status_display(self):
        placement = getattr(self, "placement", None)
        return placement.get_status_display() if placement else "Not Set"
