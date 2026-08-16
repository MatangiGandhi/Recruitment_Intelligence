from datetime import timedelta

from django.utils import timezone

from .base import AgentResult, BaseAgent

STALE_AFTER_DAYS = 7


class NotificationFollowUpAgent(BaseAgent):
    agent_name = "NOTIFICATION_FOLLOWUP"

    def process(self, candidate=None, **kwargs):
        from apps.candidates.models import Candidate
        from apps.placements.models import Placement

        cutoff = timezone.now().date() - timedelta(days=STALE_AFTER_DAYS)

        stale = (
            Candidate.objects
            .filter(
                placement__status=Placement.Status.IN_PROCESS
            )
            .exclude(
                followups__follow_up_date__gte=cutoff
            )
            .distinct()
        )

        count = stale.count()

        if count == 0:
            return AgentResult(
                success=True,
                output_summary=(
                    "No candidates are overdue for a follow-up "
                    "(7-day window)."
                ),
            )

        names = ", ".join(
            stale.values_list("name", flat=True)[:10]
        )

        summary = (
            f"Flagged {count} candidate(s) 'In Process' "
            f"with no follow-up in {STALE_AFTER_DAYS}+ days: {names}."
        )

        return AgentResult(
            success=True,
            output_summary=summary,
            requires_human_approval=False,
            proposed_changes={
                "create_followups": True,
                "notify_admins": {
                    "title": "Follow-up Reminder",
                    "message": summary,
                },
            },
        )

    def apply_changes(self, log, changes):
        from apps.candidates.models import Candidate
        from apps.placements.models import Placement
        from apps.workflow.models import FollowUp

        # ---------------------------------------------------------
        # 1. Find candidates who need follow-up
        # ---------------------------------------------------------

        cutoff = timezone.now().date() - timedelta(days=STALE_AFTER_DAYS)

        stale = (
            Candidate.objects
            .filter(
                placement__status=Placement.Status.IN_PROCESS
            )
            .exclude(
                followups__follow_up_date__gte=cutoff
            )
            .distinct()
        )

        # ---------------------------------------------------------
        # 2. Create a FollowUp record for each overdue candidate
        # ---------------------------------------------------------

        for candidate in stale:

            # Prevent duplicate AI-generated follow-up entries
            existing_task = FollowUp.objects.filter(
                candidate=candidate,
                notes__icontains="AI Follow-up Agent"
            ).exists()

            if existing_task:
                continue

            FollowUp.objects.create(
                candidate=candidate,
                follow_up_date=timezone.now().date(),
                method=FollowUp.Method.EMAIL,
                notes=(
                    "AI Follow-up Agent detected that this candidate "
                    f"has been in process for more than "
                    f"{STALE_AFTER_DAYS} days without a follow-up. "
                    "Recruiter action required."
                ),
                next_action_date=timezone.now().date() + timedelta(days=1),
                contacted_by=log.triggered_by,
            )

        # ---------------------------------------------------------
        # 3. Notify administrators
        # ---------------------------------------------------------

        payload = changes.get("notify_admins")

        if payload:
            from apps.notifications.utils import notify_admins

            notify_admins(
                payload["title"],
                payload["message"],
                notification_type="FOLLOW_UP",
            )