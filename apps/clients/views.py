from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.activitylog.utils import log_activity
from apps.core.mixins import role_required
from .forms import ClientCompanyForm
from .models import ClientCompany


@login_required
@role_required("ADMIN", "RECRUITER")
def client_list(request):
    qs = ClientCompany.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(name__icontains=q)
    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "clients/list.html", {"page_obj": page_obj, "q": q})


@login_required
@role_required("ADMIN", "RECRUITER")
def client_detail(request, pk):
    client = get_object_or_404(ClientCompany, pk=pk)
    candidates = client.candidates.select_related("freelancer_hr", "job_role", "placement").order_by("-date_assigned")
    return render(request, "clients/detail.html", {"client": client, "candidates": candidates})


@login_required
@role_required("ADMIN", "RECRUITER")
def client_create(request):
    if request.method == "POST":
        form = ClientCompanyForm(request.POST)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "CREATE", obj, f"Client company '{obj.name}' added.")
            messages.success(request, f"Client company '{obj.name}' added.")
            return redirect("clients:detail", pk=obj.pk)
    else:
        form = ClientCompanyForm()
    return render(request, "clients/form.html", {"form": form, "title": "Add Client Company"})


@login_required
@role_required("ADMIN", "RECRUITER")
def client_update(request, pk):
    client = get_object_or_404(ClientCompany, pk=pk)
    if request.method == "POST":
        form = ClientCompanyForm(request.POST, instance=client)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "UPDATE", obj, f"Client company '{obj.name}' updated.")
            messages.success(request, f"Client company '{obj.name}' updated.")
            return redirect("clients:detail", pk=obj.pk)
    else:
        form = ClientCompanyForm(instance=client)
    return render(request, "clients/form.html", {"form": form, "title": "Edit Client Company"})


@login_required
@role_required("ADMIN")
def client_delete(request, pk):
    client = get_object_or_404(ClientCompany, pk=pk)
    if request.method == "POST":
        name = client.name
        log_activity(request.user, "DELETE", client, f"Client company '{name}' deleted.")
        client.delete()
        messages.success(request, f"Client company '{name}' deleted.")
        return redirect("clients:list")
    return render(request, "clients/confirm_delete.html", {"object": client})
