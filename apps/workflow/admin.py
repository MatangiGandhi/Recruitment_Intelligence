from django.contrib import admin
from .models import FollowUp, Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("candidate", "scheduled_at", "mode", "status", "interviewer_name")
    list_filter = ("status", "mode")


@admin.register(FollowUp)
class FollowUpAdmin(admin.ModelAdmin):
    list_display = ("candidate", "follow_up_date", "method", "contacted_by")
    list_filter = ("method",)
