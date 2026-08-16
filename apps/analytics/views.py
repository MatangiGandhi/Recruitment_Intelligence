import csv
import json

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render

from apps.candidates.views import visible_candidates_for
from apps.core.mixins import role_required
from .services import build_dashboard_metrics


@login_required
def dashboard(request):
    """Page 4 — Executive/Management Dashboard. RBAC-scoped: Freelancer HRs
    see metrics for their own candidates only; Admin/Recruiter see everything."""
    qs = visible_candidates_for(request.user)
    metrics = build_dashboard_metrics(qs)
    return render(
        request,
        "analytics/dashboard.html",
        {"metrics": metrics, "metrics_json": json.dumps(metrics, default=str)},
    )


@login_required
@role_required("ADMIN", "RECRUITER")
def analytics(request):
    """Page 15 — Recruitment Analytics: the same live aggregates as the
    dashboard, with more chart detail, filterable by client/freelancer/role."""
    from apps.clients.models import ClientCompany
    from apps.freelancers.models import FreelancerHR
    from apps.jobs.models import JobRole

    qs = visible_candidates_for(request.user)

    client_id = request.GET.get("client", "").strip()
    if client_id:
        qs = qs.filter(client_company_id=client_id)
    freelancer_id = request.GET.get("freelancer", "").strip()
    if freelancer_id:
        qs = qs.filter(freelancer_hr_id=freelancer_id)
    job_role_id = request.GET.get("job_role", "").strip()
    if job_role_id:
        qs = qs.filter(job_role_id=job_role_id)

    metrics = build_dashboard_metrics(qs)
    return render(
        request,
        "analytics/analytics.html",
        {
            "metrics": metrics,
            "metrics_json": json.dumps(metrics, default=str),
            "clients": ClientCompany.objects.all(),
            "freelancers": FreelancerHR.objects.all(),
            "job_roles": JobRole.objects.all(),
            "client_id": client_id,
            "freelancer_id": freelancer_id,
            "job_role_id": job_role_id,
        },
    )


REPORT_TYPES = {
    "candidate": "Candidate Report",
    "recruitment": "Recruitment Report",
    "placement": "Placement Report",
    "freelancer": "Freelancer Report",
    "client": "Client Report",
    "financial": "Financial Report",
}


@login_required
@role_required("ADMIN", "RECRUITER")
def reports(request):
    return render(request, "analytics/reports.html", {"report_types": REPORT_TYPES})


@login_required
@role_required("ADMIN", "RECRUITER")
def export_report(request, report_type):
    if report_type not in REPORT_TYPES:
        return HttpResponse("Unknown report type.", status=404)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="zestech_{report_type}_report.csv"'
    writer = csv.writer(response)

    qs = visible_candidates_for(request.user).select_related(
        "freelancer_hr", "client_company", "job_role", "placement", "financials"
    )

    if report_type == "candidate":
        writer.writerow(["Name", "CV Status", "Email", "Phone", "Source", "Date Assigned"])
        for c in qs:
            writer.writerow([c.name, c.get_cv_status_display(), c.email, c.phone, c.get_source_display(), c.date_assigned])

    elif report_type == "recruitment":
        writer.writerow(["Candidate", "Freelancer HR", "Client Company", "Role", "CV Status", "Placement Status", "Date Assigned"])
        for c in qs:
            writer.writerow([
                c.name, c.freelancer_hr, c.client_company, c.job_role,
                c.get_cv_status_display(), c.placement_status_display, c.date_assigned,
            ])

    elif report_type == "placement":
        writer.writerow(["Candidate", "Client Company", "Role", "Placement Status", "Placement Date"])
        for c in qs:
            placement = getattr(c, "placement", None)
            writer.writerow([
                c.name, c.client_company, c.job_role,
                placement.get_status_display() if placement else "",
                placement.placement_date if placement else "",
            ])

    elif report_type == "freelancer":
        from apps.freelancers.models import FreelancerHR
        writer.writerow(["Freelancer HR", "Total Candidates", "Placed", "Placement Rate %", "Total Remuneration Earned (INR)"])
        for f in FreelancerHR.objects.all():
            writer.writerow([f.name, f.total_candidates, f.total_placed, f.placement_rate, f.total_remuneration_earned])

    elif report_type == "client":
        from apps.clients.models import ClientCompany
        writer.writerow(["Client Company", "Total Candidates", "Placed", "Total Amount Charged (INR)"])
        for cl in ClientCompany.objects.all():
            writer.writerow([cl.name, cl.total_candidates, cl.total_placed, cl.total_amount_charged])

    elif report_type == "financial":
        writer.writerow([
            "Candidate", "Client Company", "Amount Charged (INR)", "Candidate Payment (INR)",
            "Freelancer Remuneration (INR)", "Net Retained (INR)",
        ])
        for c in qs:
            fin = getattr(c, "financials", None)
            writer.writerow([
                c.name, c.client_company,
                fin.amount_charged_to_company if fin else 0,
                fin.candidate_payment if fin else 0,
                fin.freelancer_remuneration if fin else 0,
                fin.net_amount_retained if fin else 0,
            ])

    from apps.activitylog.utils import log_activity
    log_activity(request.user, "EXPORT", None, f"Exported {REPORT_TYPES[report_type]} (CSV).")

    return response
