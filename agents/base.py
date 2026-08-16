import json
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AgentResult:
    success: bool
    output_summary: str
    requires_human_approval: bool = False
    proposed_changes: dict = field(default_factory=dict)
    error: str = ""


class BaseAgent:
    agent_name = None  # must match AgentExecutionLog.AgentName value

    def run(self, *, triggered_by=None, candidate=None, **kwargs):
        from apps.agents.models import AgentExecutionLog

        input_summary = self.describe_input(candidate=candidate, **kwargs)
        try:
            result = self.process(candidate=candidate, **kwargs)
        except Exception as exc:  # defensive — an agent must never crash the request
            result = AgentResult(success=False, output_summary="", error=str(exc))

        if result.success and result.requires_human_approval:
            status = AgentExecutionLog.Status.PENDING_APPROVAL
        elif result.success:
            status = AgentExecutionLog.Status.SUCCESS
        else:
            status = AgentExecutionLog.Status.FAILED

        log = AgentExecutionLog.objects.create(
            agent_name=self.agent_name,
            candidate=candidate,
            input_summary=input_summary,
            output_summary=result.output_summary if result.success else f"FAILED: {result.error}",
            status=status,
            requires_human_approval=result.requires_human_approval,
            triggered_by=triggered_by,
            proposed_changes_json=json.dumps(result.proposed_changes or {}),
        )

        if result.success and not result.requires_human_approval and result.proposed_changes:
            self.apply_changes(log, result.proposed_changes)

        return log

    def describe_input(self, candidate=None, **kwargs):
        base = f"candidate='{candidate.name}'" if candidate else "batch run (no single candidate)"
        extra = ", ".join(f"{k}={v}" for k, v in kwargs.items() if k != "triggered_by")
        return f"{base}{(' | ' + extra) if extra else ''}"

    def process(self, candidate=None, **kwargs) -> AgentResult:
        raise NotImplementedError

    def apply_changes(self, log, changes: dict):
        """Override in subclasses that write to the database (immediately,
        or when a human approves a pending suggestion)."""
        return None
