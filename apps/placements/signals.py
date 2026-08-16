"""
Every Candidate automatically gets exactly one Placement (default: In Process)
and one FinancialTransaction (all amounts 0) row the moment it is created —
this mirrors the source Excel structure (every row always has both a
Placement Status and four money columns, even when they're blank/zero).
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.candidates.models import Candidate
from .models import FinancialTransaction, Placement


@receiver(post_save, sender=Candidate)
def create_related_placement_and_financials(sender, instance, created, **kwargs):
    if created:
        Placement.objects.get_or_create(candidate=instance, defaults={"status": Placement.Status.IN_PROCESS})
        FinancialTransaction.objects.get_or_create(candidate=instance)
