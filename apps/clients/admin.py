from django.contrib import admin
from .models import ClientCompany


@admin.register(ClientCompany)
class ClientCompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "industry", "is_active", "total_candidates", "total_placed")
    search_fields = ("name",)
    list_filter = ("is_active",)
