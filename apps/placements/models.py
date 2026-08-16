from django.conf import settings
from django.db import models

from apps.candidates.models import Candidate


class Placement(models.Model):
    """Placement outcome for a candidate. Excel: 'Placement Status'."""

    class Status(models.TextChoices):
        NOT_PLACED = "NOT_PLACED", "Not Placed"
        PLACED = "PLACED", "Placed"
        IN_PROCESS = "IN_PROCESS", "In Process"
        CV_NOT_WORKED_ON = "CV_NOT_WORKED_ON", "CV Not Worked On"

    candidate = models.OneToOneField(Candidate, on_delete=models.CASCADE, related_name="placement")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROCESS)

    # --- Future / system fields (not present in the source Excel dataset) ---
    placement_date = models.DateField(null=True, blank=True, help_text="Future field — not in source Excel data.")
    notes = models.TextField(blank=True, help_text="Future field.")
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "placements_placement"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.candidate.name} — {self.get_status_display()}"


class FinancialTransaction(models.Model):
    """
    Financial ledger row for a candidate, mapping directly to the four
    money columns in the source Excel dataset.
    """

    candidate = models.OneToOneField(Candidate, on_delete=models.CASCADE, related_name="financials")
    amount_charged_to_company = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    candidate_payment = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    freelancer_remuneration = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_amount_retained = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "placements_financialtransaction"
        ordering = ["-updated_at"]

    def __str__(self):
        return f"Financials — {self.candidate.name}"

    def save(self, *args, **kwargs):
        # Net amount = amount charged - freelancer remuneration (mirrors the
        # relationship visible across the source Excel rows).
        if self.net_amount_retained in (None, 0) and self.amount_charged_to_company:
            self.net_amount_retained = self.amount_charged_to_company - self.freelancer_remuneration
        super().save(*args, **kwargs)
