from django.contrib import admin
from .models import Candidate


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ("name", "cv_status", "freelancer_hr", "client_company", "job_role", "date_assigned", "source")
    list_filter = ("cv_status", "source", "client_company")
    search_fields = ("name", "email")
    date_hierarchy = "date_assigned"
