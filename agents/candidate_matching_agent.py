"""
Candidate Matching Agent
-------------------------
INPUT       -> a candidate record.
PROCESSING  -> deterministic: (1) fuzzy string match (Python difflib) of the
               candidate's role against the active Job Role catalog, and
               (2) ranks client companies by their historical placement
               count for that role.
OUTPUT      -> closest-matching role titles + a suggested client company.
DB UPDATE   -> proposes assigning the suggested client company.
HUMAN APPROVAL -> REQUIRED — matching a candidate to a paying client is a
               business-sensitive decision, so the suggestion sits as
               'Pending Human Approval' until a recruiter approves it from
               the AI Agent Command Center.
"""
import difflib

from .base import AgentResult, BaseAgent


class CandidateMatchingAgent(BaseAgent):
    agent_name = "CANDIDATE_MATCHING"

    def process(self, candidate=None, **kwargs):
        if candidate is None:
            return AgentResult(success=False, output_summary="", error="A candidate is required for matching.")

        from apps.jobs.models import JobRole
        from apps.placements.models import Placement

        role_titles = list(JobRole.objects.filter(is_active=True).values_list("title", flat=True))
        target = candidate.job_role.title if candidate.job_role else candidate.name
        best_matches = difflib.get_close_matches(target, role_titles, n=3, cutoff=0.3) if role_titles else []

        client_suggestion = None
        if candidate.job_role:
            placed_companies = Placement.objects.filter(
                status=Placement.Status.PLACED, candidate__job_role=candidate.job_role
            ).values_list("candidate__client_company__name", flat=True)
            counts = {}
            for name in placed_companies:
                if name:
                    counts[name] = counts.get(name, 0) + 1
            if counts:
                client_suggestion = max(counts, key=counts.get)

        summary = f"Closest matching role titles for '{target}': {', '.join(best_matches) or 'none found'}."
        needs_approval = False
        proposed = {}
        if client_suggestion and not candidate.client_company_id:
            summary += f" Recommended client company (strongest placement history for this role): {client_suggestion}."
            needs_approval = True
            proposed = {"suggested_client_company": client_suggestion}
        elif candidate.client_company_id:
            summary += " Candidate is already assigned to a client company — no reassignment proposed."

        return AgentResult(success=True, output_summary=summary, requires_human_approval=needs_approval, proposed_changes=proposed)

    def apply_changes(self, log, changes):
        name = changes.get("suggested_client_company")
        if not (name and log.candidate) or log.candidate.client_company_id:
            return
        from apps.clients.models import ClientCompany

        company = ClientCompany.objects.filter(name=name).first()
        if company:
            log.candidate.client_company = company
            log.candidate.save(update_fields=["client_company"])
