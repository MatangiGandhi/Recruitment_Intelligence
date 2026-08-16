from django.contrib import admin
from .models import AgentExecutionLog


@admin.register(AgentExecutionLog)
class AgentExecutionLogAdmin(admin.ModelAdmin):
    list_display = ("agent_name", "candidate", "status", "requires_human_approval", "triggered_by", "created_at")
    list_filter = ("agent_name", "status")
