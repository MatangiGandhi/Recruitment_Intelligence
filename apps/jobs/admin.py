from django.contrib import admin
from .models import JobRole


@admin.register(JobRole)
class JobRoleAdmin(admin.ModelAdmin):
    list_display = ("title", "department", "is_active", "total_candidates", "total_placed")
    search_fields = ("title",)
