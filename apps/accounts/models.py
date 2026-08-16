from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model. Extends Django's AbstractUser with the `role`
    field that drives RBAC across the whole platform (see apps.core.mixins).
    """

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin / Management"
        RECRUITER = "RECRUITER", "Internal Recruiter"
        FREELANCER = "FREELANCER", "Freelancer HR"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.RECRUITER)

    # --- Future / system fields (not present in the source Excel dataset) ---
    phone = models.CharField(max_length=20, blank=True, help_text="System field — optional.")
    must_change_password = models.BooleanField(
        default=False, help_text="System field — force password change on next login."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "accounts_user"
        ordering = ["username"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def display_name(self):
        return self.get_full_name() or self.username
