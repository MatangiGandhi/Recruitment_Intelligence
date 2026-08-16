"""
Interview Coordination Agent
------------------------------
INPUT       -> a candidate record.
PROCESSING  -> deterministic scheduling: proposes the next available slot
               2 business days out at 11:00 AM (a simple, explainable rule —
               not a real calendar/availability lookup).
OUTPUT      -> a proposed interview date/time + mode.
DB UPDATE   -> proposes creating an Interview row.
HUMAN APPROVAL -> REQUIRED — booking an interview slot and naming an
               interviewer is a real-world commitment; the agent only
               drafts the proposal. A recruiter must approve it from the
               AI Agent Command Center before the Interview record (and
               any candidate/interviewer communication) is created.
"""
from datetime import timedelta

from django.utils import timezone

from .base import AgentResult, BaseAgent


class InterviewCoordinationAgent(BaseAgent):
    agent_name = "INTERVIEW_COORDINATION"

    def process(self, candidate=None, **kwargs):
        if candidate is None:
            return AgentResult(success=False, output_summary="", error="A candidate is required to coordinate an interview.")

        proposed_dt = (timezone.now() + timedelta(days=2)).replace(hour=11, minute=0, second=0, microsecond=0)
        summary = (
            f"Proposed interview slot for {candidate.name}: "
            f"{proposed_dt.strftime('%A, %d %b %Y at %I:%M %p')} (Online). "
            f"Awaiting recruiter confirmation before the slot is booked."
        )
        return AgentResult(
            success=True,
            output_summary=summary,
            requires_human_approval=True,
            proposed_changes={
                "create_interview": {
                    "scheduled_at": proposed_dt.isoformat(),
                    "mode": "ONLINE",
                    "status": "SCHEDULED",
                }
            },
        )

    def apply_changes(self, log, changes):
        payload = changes.get("create_interview")
        if not (payload and log.candidate):
            return
        from django.utils.dateparse import parse_datetime

        from apps.workflow.models import Interview

        Interview.objects.create(
            candidate=log.candidate,
            scheduled_at=parse_datetime(payload["scheduled_at"]),
            mode=payload.get("mode", "ONLINE"),
            status=payload.get("status", "SCHEDULED"),
            interviewer_name="AI Agent Suggested — confirm interviewer",
        )
