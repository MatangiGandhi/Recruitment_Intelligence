from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.activitylog.utils import log_activity
from apps.core.mixins import role_required
from .forms import FreelancerHRForm
from .models import FreelancerHR


@login_required
@role_required("ADMIN", "RECRUITER")
def freelancer_list(request):
    qs = FreelancerHR.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(name__icontains=q)
    status = request.GET.get("status", "")
    if status == "active":
        qs = qs.filter(is_active=True)
    elif status == "inactive":
        qs = qs.filter(is_active=False)

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "freelancers/list.html", {"page_obj": page_obj, "q": q, "status": status})


@login_required
@role_required("ADMIN", "RECRUITER")
def freelancer_detail(request, pk):
    freelancer = get_object_or_404(FreelancerHR, pk=pk)
    candidates = freelancer.candidates.select_related("client_company", "job_role", "placement").order_by("-date_assigned")
    return render(request, "freelancers/detail.html", {"freelancer": freelancer, "candidates": candidates})


@login_required
@role_required("ADMIN", "RECRUITER")
def freelancer_create(request):
    if request.method == "POST":
        form = FreelancerHRForm(request.POST)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "CREATE", obj, f"Freelancer HR '{obj.name}' added.")
            messages.success(request, f"Freelancer HR '{obj.name}' added.")
            return redirect("freelancers:detail", pk=obj.pk)
    else:
        form = FreelancerHRForm()
    return render(request, "freelancers/form.html", {"form": form, "title": "Add Freelancer HR"})


@login_required
@role_required("ADMIN", "RECRUITER")
def freelancer_update(request, pk):
    freelancer = get_object_or_404(FreelancerHR, pk=pk)
    if request.method == "POST":
        form = FreelancerHRForm(request.POST, instance=freelancer)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "UPDATE", obj, f"Freelancer HR '{obj.name}' updated.")
            messages.success(request, f"Freelancer HR '{obj.name}' updated.")
            return redirect("freelancers:detail", pk=obj.pk)
    else:
        form = FreelancerHRForm(instance=freelancer)
    return render(request, "freelancers/form.html", {"form": form, "title": "Edit Freelancer HR"})


@login_required
@role_required("ADMIN")
def freelancer_delete(request, pk):
    freelancer = get_object_or_404(FreelancerHR, pk=pk)
    if request.method == "POST":
        name = freelancer.name
        log_activity(request.user, "DELETE", freelancer, f"Freelancer HR '{name}' deleted.")
        freelancer.delete()
        messages.success(request, f"Freelancer HR '{name}' deleted.")
        return redirect("freelancers:list")
    return render(request, "freelancers/confirm_delete.html", {"object": freelancer})
