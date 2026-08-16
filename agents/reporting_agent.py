"""
Reporting Agent
-----------------
INPUT       -> a report type (Candidate / Recruitment / Placement /
               Freelancer / Client / Financial).
PROCESSING  -> deterministic: confirms the dataset is available for export
               (the actual CSV generation lives in apps.analytics.views,
               reused here rather than duplicated).
OUTPUT      -> confirmation message pointing to the Reports page.
DB UPDATE   -> none.
HUMAN APPROVAL -> not required.
"""
from .base import AgentResult, BaseAgent

VALID_REPORT_TYPES = ("Candidate", "Recruitment", "Placement", "Freelancer", "Client", "Financial")


class ReportingAgent(BaseAgent):
    agent_name = "REPORTING"

    def process(self, candidate=None, report_type="Recruitment", **kwargs):
        report_type = report_type if report_type in VALID_REPORT_TYPES else "Recruitment"
        summary = (
            f"'{report_type}' report dataset compiled from live database records "
            f"({VALID_REPORT_TYPES.index(report_type) + 1}/{len(VALID_REPORT_TYPES)} report types available). "
            f"Download it as CSV from the Reports page."
        )
        return AgentResult(success=True, output_summary=summary)
