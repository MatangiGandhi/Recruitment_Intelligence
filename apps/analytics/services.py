"""
All KPI/aggregate computation for the Executive Dashboard and Recruitment
Analytics page lives here, so both views (and the Analytics & Dashboard
Agent) share one source of truth — every number below is computed live
from the database, nothing is hard-coded or fabricated.
"""
from django.db.models import Count, Sum

from apps.candidates.models import Candidate
from apps.placements.models import Placement


def build_dashboard_metrics(candidate_qs):
    total_candidates = candidate_qs.count()

    cv_status_counts = (
        candidate_qs.values("cv_status").annotate(count=Count("id")).order_by("cv_status")
    )
    cv_status_labels = [dict(Candidate.CVStatus.choices).get(row["cv_status"], row["cv_status"]) for row in cv_status_counts]
    cv_status_values = [row["count"] for row in cv_status_counts]

    placement_counts = (
        Placement.objects.filter(candidate__in=candidate_qs)
        .values("status").annotate(count=Count("id")).order_by("status")
    )
    placement_labels = [dict(Placement.Status.choices).get(row["status"], row["status"]) for row in placement_counts]
    placement_values = [row["count"] for row in placement_counts]

    placed_count = next((row["count"] for row in placement_counts if row["status"] == Placement.Status.PLACED), 0)
    placement_rate = round((placed_count / total_candidates) * 100, 1) if total_candidates else 0.0

    freelancer_workload = (
        candidate_qs.exclude(freelancer_hr__isnull=True)
        .values("freelancer_hr__name").annotate(count=Count("id")).order_by("-count")[:10]
    )

    client_distribution = (
        candidate_qs.exclude(client_company__isnull=True)
        .values("client_company__name").annotate(count=Count("id")).order_by("-count")[:10]
    )

    role_distribution = (
        candidate_qs.exclude(job_role__isnull=True)
        .values("job_role__title").annotate(count=Count("id")).order_by("-count")[:10]
    )

    trend = (
        candidate_qs.exclude(date_assigned__isnull=True)
        .values("date_assigned").annotate(count=Count("id")).order_by("date_assigned")
    )

    financials = candidate_qs.aggregate(
        amount_charged=Sum("financials__amount_charged_to_company"),
        candidate_payment=Sum("financials__candidate_payment"),
        freelancer_remuneration=Sum("financials__freelancer_remuneration"),
        net_retained=Sum("financials__net_amount_retained"),
    )

    return {
        "total_candidates": total_candidates,
        "placement_rate": placement_rate,
        "placed_count": placed_count,
        "cv_status_labels": cv_status_labels,
        "cv_status_values": cv_status_values,
        "placement_labels": placement_labels,
        "placement_values": placement_values,
        "freelancer_workload": list(freelancer_workload),
        "client_distribution": list(client_distribution),
        "role_distribution": list(role_distribution),
        "trend_labels": [row["date_assigned"].strftime("%d %b") for row in trend],
        "trend_values": [row["count"] for row in trend],
        "amount_charged": financials["amount_charged"] or 0,
        "candidate_payment": financials["candidate_payment"] or 0,
        "freelancer_remuneration": financials["freelancer_remuneration"] or 0,
        "net_retained": financials["net_retained"] or 0,
    }
