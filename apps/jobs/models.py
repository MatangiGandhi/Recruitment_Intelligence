from django.db import models


class JobRole(models.Model):
    """A recruitment role/title ZesTechinc recruits for (e.g. Accountant)."""

    title = models.CharField(max_length=150, unique=True)  # Excel: "Role Applied For"

    # --- Future / system fields (not present in the source Excel dataset) ---
    department = models.CharField(max_length=100, blank=True, help_text="Future field — not in source Excel data.")
    description = models.TextField(blank=True, help_text="Future field.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "jobs_jobrole"
        ordering = ["title"]
        verbose_name = "Job Role"
        verbose_name_plural = "Job Roles"

    def __str__(self):
        return self.title

    @property
    def total_candidates(self):
        return self.candidates.count()

    @property
    def total_placed(self):
        return self.candidates.filter(placement__status="PLACED").count()
