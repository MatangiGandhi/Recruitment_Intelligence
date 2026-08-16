from django.db import models


class ClientCompany(models.Model):
    """A hiring company that ZesTechinc recruits candidates for."""

    name = models.CharField(max_length=200, unique=True)  # Excel: "Client Company"

    # --- Future / system fields (not present in the source Excel dataset) ---
    industry = models.CharField(max_length=100, blank=True, help_text="Future field — not in source Excel data.")
    contact_person = models.CharField(max_length=150, blank=True, help_text="Future field.")
    contact_email = models.EmailField(blank=True, help_text="Future field.")
    contact_phone = models.CharField(max_length=20, blank=True, help_text="Future field.")
    address = models.CharField(max_length=255, blank=True, help_text="Future field.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "clients_clientcompany"
        ordering = ["name"]
        verbose_name = "Client Company"
        verbose_name_plural = "Client Companies"

    def __str__(self):
        return self.name

    @property
    def total_candidates(self):
        return self.candidates.count()

    @property
    def total_placed(self):
        return self.candidates.filter(placement__status="PLACED").count()

    @property
    def total_amount_charged(self):
        from django.db.models import Sum
        result = self.candidates.aggregate(total=Sum("financials__amount_charged_to_company"))
        return result["total"] or 0
