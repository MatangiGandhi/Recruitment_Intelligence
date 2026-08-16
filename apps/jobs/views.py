from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.activitylog.utils import log_activity
from apps.core.mixins import role_required
from .forms import JobRoleForm
from .models import JobRole


@login_required
@role_required("ADMIN", "RECRUITER")
def job_list(request):
    qs = JobRole.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(title__icontains=q)
    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "jobs/list.html", {"page_obj": page_obj, "q": q})


@login_required
@role_required("ADMIN", "RECRUITER")
def job_detail(request, pk):
    role = get_object_or_404(JobRole, pk=pk)
    candidates = role.candidates.select_related("client_company", "freelancer_hr", "placement").order_by("-date_assigned")
    return render(request, "jobs/detail.html", {"role": role, "candidates": candidates})


@login_required
@role_required("ADMIN", "RECRUITER")
def job_create(request):
    if request.method == "POST":
        form = JobRoleForm(request.POST)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "CREATE", obj, f"Job role '{obj.title}' added.")
            messages.success(request, f"Job role '{obj.title}' added.")
            return redirect("jobs:detail", pk=obj.pk)
    else:
        form = JobRoleForm()
    return render(request, "jobs/form.html", {"form": form, "title": "Add Job Role"})


@login_required
@role_required("ADMIN", "RECRUITER")
def job_update(request, pk):
    role = get_object_or_404(JobRole, pk=pk)
    if request.method == "POST":
        form = JobRoleForm(request.POST, instance=role)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "UPDATE", obj, f"Job role '{obj.title}' updated.")
            messages.success(request, f"Job role '{obj.title}' updated.")
            return redirect("jobs:detail", pk=obj.pk)
    else:
        form = JobRoleForm(instance=role)
    return render(request, "jobs/form.html", {"form": form, "title": "Edit Job Role"})


@login_required
@role_required("ADMIN")
def job_delete(request, pk):
    role = get_object_or_404(JobRole, pk=pk)
    if request.method == "POST":
        title = role.title
        log_activity(request.user, "DELETE", role, f"Job role '{title}' deleted.")
        role.delete()
        messages.success(request, f"Job role '{title}' deleted.")
        return redirect("jobs:list")
    return render(request, "jobs/confirm_delete.html", {"object": role})
