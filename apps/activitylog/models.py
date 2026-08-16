from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    """
    System-wide audit trail. Written explicitly via apps.activitylog.utils.log_activity()
    from views/services/agents whenever an important action occurs — this keeps the
    audit story simple and easy to reason about (vs. blanket model-signal logging,
    which tends to log noise and miss request-level context like "who").
    """

    class Action(models.TextChoices):
        CREATE = "CREATE", "Created"
        UPDATE = "UPDATE", "Updated"
        DELETE = "DELETE", "Deleted"
        LOGIN = "LOGIN", "Logged in"
        APPROVE = "APPROVE", "Approved"
        REJECT = "REJECT", "Rejected"
        EXPORT = "EXPORT", "Exported"
        AGENT_RUN = "AGENT_RUN", "AI Agent Executed"
        IMPORT = "IMPORT", "Data Imported"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="activity_logs"
    )
    action = models.CharField(max_length=20, choices=Action.choices)
    model_name = models.CharField(max_length=100, blank=True)
    object_repr = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "activitylog_entry"
        ordering = ["-timestamp"]
        verbose_name = "Activity Log Entry"
        verbose_name_plural = "Activity Log Entries"

    def __str__(self):
        who = self.user.username if self.user else "System"
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {who} — {self.get_action_display()} {self.object_repr}"
