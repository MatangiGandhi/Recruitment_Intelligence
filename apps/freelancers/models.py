from django.conf import settings
from django.db import models


class FreelancerHR(models.Model):
    """Freelance HR partner who sources/manages candidates for ZesTechinc."""

    name = models.CharField(max_length=150)  # Excel: "Freelancer HR Name"

    # --- Future / system fields (not present in the source Excel dataset) ---
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="freelancer_profile", help_text="System field — linked login account, if any.",
    )
    email = models.EmailField(blank=True, help_text="Future field — not in source Excel data.")
    phone = models.CharField(max_length=20, blank=True, help_text="Future field — not in source Excel data.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "freelancers_freelancerhr"
        ordering = ["name"]
        verbose_name = "Freelancer HR"
        verbose_name_plural = "Freelancer HRs"

    def __str__(self):
        return self.name

    @property
    def total_candidates(self):
        return self.candidates.count()

    @property
    def total_placed(self):
        return self.candidates.filter(placement__status="PLACED").count()

    @property
    def placement_rate(self):
        total = self.total_candidates
        return round((self.total_placed / total) * 100, 1) if total else 0.0

    @property
    def total_remuneration_earned(self):
        from django.db.models import Sum
        result = self.candidates.aggregate(total=Sum("financials__freelancer_remuneration"))
        return result["total"] or 0
