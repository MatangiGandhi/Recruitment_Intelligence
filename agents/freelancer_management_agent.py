"""
Freelancer Management Agent
-----------------------------
INPUT       -> (optional) an unassigned candidate.
PROCESSING  -> deterministic: ranks active Freelancer HRs by current
               candidate workload (ascending — least loaded first).
OUTPUT      -> workload ranking + recommended next assignment.
DB UPDATE   -> proposes assigning the least-loaded freelancer to the candidate.
HUMAN APPROVAL -> REQUIRED — reassigning ownership of a candidate to a
               freelancer is a coordination decision left to a human.
"""
from .base import AgentResult, BaseAgent


class FreelancerManagementAgent(BaseAgent):
    agent_name = "FREELANCER_MANAGEMENT"

    def process(self, candidate=None, **kwargs):
        from apps.freelancers.models import FreelancerHR

        active = list(FreelancerHR.objects.filter(is_active=True))
        if not active:
            return AgentResult(success=True, output_summary="No active Freelancer HRs on file.")

        ranked = sorted(active, key=lambda f: f.total_candidates)
        best = ranked[0]
        summary = "Workload ranking (active candidates, lowest first): " + ", ".join(
            f"{f.name} ({f.total_candidates})" for f in ranked[:6]
        ) + f". Recommended next assignment: {best.name}."

        proposed = {}
        needs_approval = False
        if candidate is not None and not candidate.freelancer_hr_id:
            proposed = {"suggested_freelancer_hr_id": best.id, "suggested_freelancer_hr_name": best.name}
            needs_approval = True
            summary += f" Proposing to assign '{candidate.name}' to {best.name}."

        return AgentResult(success=True, output_summary=summary, requires_human_approval=needs_approval, proposed_changes=proposed)

    def apply_changes(self, log, changes):
        fid = changes.get("suggested_freelancer_hr_id")
        if fid and log.candidate and not log.candidate.freelancer_hr_id:
            log.candidate.freelancer_hr_id = fid
            log.candidate.save(update_fields=["freelancer_hr"])
