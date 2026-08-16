"""
Approve / reject flow for agent suggestions that require human approval.
"""

import json

from django.utils import timezone

from apps.activitylog.utils import log_activity
from .models import AgentExecutionLog


def approve_agent_log(log: AgentExecutionLog, approved_by):
    from agents.registry import get_agent

    agent = get_agent(log.agent_name)

    if not agent:
        raise ValueError(f"Agent not found: {log.agent_name}")

    changes = json.loads(log.proposed_changes_json or "{}")

    if changes:
        agent.apply_changes(log, changes)

    log.status = AgentExecutionLog.Status.APPROVED
    log.approved_by = approved_by
    log.approved_at = timezone.now()
    log.save(
        update_fields=[
            "status",
            "approved_by",
            "approved_at",
        ]
    )

    try:
        log_activity(
            user=approved_by,
            action="AGENT_APPROVED",
            description=f"Approved {log.get_agent_name_display()}",
        )
    except Exception:
        pass

    return log


def reject_agent_log(log: AgentExecutionLog, rejected_by):
    log.status = AgentExecutionLog.Status.REJECTED
    log.approved_by = rejected_by
    log.approved_at = timezone.now()
    log.save(
        update_fields=[
            "status",
            "approved_by",
            "approved_at",
        ]
    )

    try:
        log_activity(
            user=rejected_by,
            action="AGENT_REJECTED",
            description=f"Rejected {log.get_agent_name_display()}",
        )
    except Exception:
        pass

    return log