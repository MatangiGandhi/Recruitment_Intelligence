from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.activitylog.utils import log_activity
from apps.clients.models import ClientCompany
from apps.freelancers.models import FreelancerHR
from apps.jobs.models import JobRole
from .forms import CandidateForm, FreelancerCandidateStatusForm
from .models import Candidate


def visible_candidates_for(user):
    """RBAC queryset scoping: Freelancer HRs only ever see their own candidates."""
    qs = Candidate.objects.select_related("freelancer_hr", "client_company", "job_role", "placement", "financials")
    if user.is_superuser or user.role in ("ADMIN", "RECRUITER"):
        return qs
    return qs.filter(freelancer_hr__user=user)


@login_required
def candidate_list(request):
    qs = visible_candidates_for(request.user)

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(name__icontains=q)

    cv_status = request.GET.get("cv_status", "").strip()
    if cv_status:
        qs = qs.filter(cv_status=cv_status)

    placement_status = request.GET.get("placement_status", "").strip()
    if placement_status:
        qs = qs.filter(placement__status=placement_status)

    client_id = request.GET.get("client", "").strip()
    if client_id:
        qs = qs.filter(client_company_id=client_id)

    freelancer_id = request.GET.get("freelancer", "").strip()
    if freelancer_id:
        qs = qs.filter(freelancer_hr_id=freelancer_id)

    job_role_id = request.GET.get("job_role", "").strip()
    if job_role_id:
        qs = qs.filter(job_role_id=job_role_id)

    sort = request.GET.get("sort", "-date_assigned")
    allowed_sorts = {
        "name", "-name", "date_assigned", "-date_assigned", "cv_status", "-cv_status",
    }
    if sort in allowed_sorts:
        qs = qs.order_by(sort)

    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    from apps.placements.models import Placement

    return render(
        request,
        "candidates/list.html",
        {
            "page_obj": page_obj,
            "q": q,
            "cv_status": cv_status,
            "placement_status": placement_status,
            "client_id": client_id,
            "freelancer_id": freelancer_id,
            "job_role_id": job_role_id,
            "sort": sort,
            "cv_status_choices": Candidate.CVStatus.choices,
            "placement_status_choices": Placement.Status.choices,
            "clients": ClientCompany.objects.all(),
            "freelancers": FreelancerHR.objects.all(),
            "job_roles": JobRole.objects.all(),
        },
    )


@login_required
def candidate_detail(request, pk):
    candidate = get_object_or_404(visible_candidates_for(request.user), pk=pk)
    return render(request, "candidates/detail.html", {"candidate": candidate})


@login_required
def candidate_create(request):
    if not (request.user.is_superuser or request.user.role in ("ADMIN", "RECRUITER")):
        raise PermissionDenied("Only Admin/Recruiter can add candidates.")

    if request.method == "POST":
        form = CandidateForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.source = Candidate.Source.MANUAL
            obj.save()
            log_activity(request.user, "CREATE", obj, f"Candidate '{obj.name}' added.")
            messages.success(request, f"Candidate '{obj.name}' added.")
            return redirect("candidates:detail", pk=obj.pk)
    else:
        form = CandidateForm()
    return render(request, "candidates/form.html", {"form": form, "title": "Add Candidate"})


@login_required
def candidate_update(request, pk):
    candidate = get_object_or_404(visible_candidates_for(request.user), pk=pk)
    is_privileged = request.user.is_superuser or request.user.role in ("ADMIN", "RECRUITER")
    FormClass = CandidateForm if is_privileged else FreelancerCandidateStatusForm

    if request.method == "POST":
        form = FormClass(request.POST, request.FILES, instance=candidate)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "UPDATE", obj, f"Candidate '{obj.name}' updated.")
            messages.success(request, f"Candidate '{obj.name}' updated.")
            return redirect("candidates:detail", pk=obj.pk)
    else:
        form = FormClass(instance=candidate)
    return render(
        request,
        "candidates/form.html",
        {"form": form, "title": "Edit Candidate", "limited": not is_privileged},
    )


@login_required
def candidate_delete(request, pk):
    if not (request.user.is_superuser or request.user.role == "ADMIN"):
        raise PermissionDenied("Only Admin can delete candidates.")
    candidate = get_object_or_404(Candidate, pk=pk)
    if request.method == "POST":
        name = candidate.name
        log_activity(request.user, "DELETE", candidate, f"Candidate '{name}' deleted.")
        candidate.delete()
        messages.success(request, f"Candidate '{name}' deleted.")
        return redirect("candidates:list")
    return render(request, "candidates/confirm_delete.html", {"object": candidate})
