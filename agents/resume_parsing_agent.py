"""
Resume Parsing Agent
---------------------
INPUT       -> the candidate's on-file text (name / role applied for / client
               company — the demo dataset has no uploaded resume text, so
               parsing runs against whatever descriptive text exists on the
               record; a real deployment would parse the uploaded resume file).
PROCESSING  -> deterministic keyword scan against a fixed skills list.
OUTPUT      -> detected keyword list.
DB UPDATE   -> moves CV Status to 'Reviewed'. Applied immediately (routine,
               reversible via the Candidate edit screen).
HUMAN APPROVAL -> not required.
"""
from .base import AgentResult, BaseAgent

SKILL_KEYWORDS = [
    "excel", "tally", "gst", "accounting", "sales", "marketing", "customer service",
    "cnc", "vmc", "cctv", "communication", "hr", "training", "computer", "office",
    "front office", "operator",
]


class ResumeParsingAgent(BaseAgent):
    agent_name = "RESUME_PARSING"

    def process(self, candidate=None, resume_text="", **kwargs):
        if candidate is None:
            return AgentResult(success=False, output_summary="", error="A candidate is required for resume parsing.")

        source_text = resume_text or " ".join(
            filter(None, [candidate.name, str(candidate.job_role or ""), str(candidate.client_company or "")])
        )
        text_lower = source_text.lower()
        found = [kw for kw in SKILL_KEYWORDS if kw in text_lower]

        summary = (
            f"Parsed on-file profile text for {candidate.name}. "
            f"Detected keyword(s): {', '.join(found) if found else 'none — manual review recommended'}. "
            f"CV Status moved to 'Reviewed'."
        )
        return AgentResult(
            success=True,
            output_summary=summary,
            requires_human_approval=False,
            proposed_changes={"set_cv_status": "REVIEWED"},
        )

    def apply_changes(self, log, changes):
        status = changes.get("set_cv_status")
        if status and log.candidate:
            log.candidate.cv_status = status
            log.candidate.save(update_fields=["cv_status"])
