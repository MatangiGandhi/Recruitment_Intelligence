"""
Analytics & Dashboard Agent
------------------------------
INPUT       -> none (batch).
PROCESSING  -> deterministic aggregation over live database records
               (counts, rate calculation) — the same aggregation the
               Executive Dashboard itself uses.
OUTPUT      -> a one-line KPI snapshot.
DB UPDATE   -> none — the dashboard always reads live data; this agent
               exists to represent the "Analytics & Dashboard Agent" step
               of the workflow and to log a point-in-time snapshot for
               audit/history purposes.
HUMAN APPROVAL -> not required.
"""
from .base import AgentResult, BaseAgent


class AnalyticsDashboardAgent(BaseAgent):
    agent_name = "ANALYTICS_DASHBOARD"

    def process(self, candidate=None, **kwargs):
        from apps.candidates.models import Candidate
        from apps.placements.models import Placement

        total = Candidate.objects.count()
        placed = Placement.objects.filter(status=Placement.Status.PLACED).count()
        in_process = Placement.objects.filter(status=Placement.Status.IN_PROCESS).count()
        rate = round((placed / total) * 100, 1) if total else 0.0

        summary = (
            f"Snapshot refreshed: {total} candidates on file, {placed} placed "
            f"({rate}% placement rate), {in_process} currently in process."
        )
        return AgentResult(success=True, output_summary=summary)
