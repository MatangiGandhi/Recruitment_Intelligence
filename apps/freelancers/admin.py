from django.contrib import admin
from .models import FreelancerHR


@admin.register(FreelancerHR)
class FreelancerHRAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "is_active", "total_candidates", "placement_rate")
    search_fields = ("name", "email")
    list_filter = ("is_active",)
