from django.contrib import admin
from .models import FinancialTransaction, Placement


@admin.register(Placement)
class PlacementAdmin(admin.ModelAdmin):
    list_display = ("candidate", "status", "placement_date", "updated_at")
    list_filter = ("status",)


@admin.register(FinancialTransaction)
class FinancialTransactionAdmin(admin.ModelAdmin):
    list_display = ("candidate", "amount_charged_to_company", "candidate_payment", "freelancer_remuneration", "net_amount_retained")
