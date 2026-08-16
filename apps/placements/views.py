from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.activitylog.utils import log_activity
from apps.candidates.models import Candidate
from apps.core.mixins import role_required
from apps.notifications.utils import notify_admins
from .forms import FinancialTransactionForm, PlacementForm
from .models import Placement


@login_required
@role_required("ADMIN", "RECRUITER")
def placement_list(request):
    qs = Placement.objects.select_related(
        "candidate", "candidate__client_company", "candidate__freelancer_hr", "candidate__financials"
    ).all()

    status = request.GET.get("status", "").strip()
    if status:
        qs = qs.filter(status=status)

    client_id = request.GET.get("client", "").strip()
    if client_id:
        qs = qs.filter(candidate__client_company_id=client_id)

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(candidate__name__icontains=q)

    sort = request.GET.get("sort", "-updated_at")
    allowed_sorts = {"updated_at", "-updated_at", "candidate__name", "-candidate__name", "status", "-status"}
    if sort in allowed_sorts:
        qs = qs.order_by(sort)

    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    from apps.clients.models import ClientCompany

    return render(
        request,
        "placements/list.html",
        {
            "page_obj": page_obj,
            "status_choices": Placement.Status.choices,
            "clients": ClientCompany.objects.all(),
            "status": status,
            "client_id": client_id,
            "q": q,
            "sort": sort,
        },
    )


@login_required
@role_required("ADMIN", "RECRUITER")
def placement_update(request, pk):
    candidate = get_object_or_404(Candidate, pk=pk)
    placement, _ = Placement.objects.get_or_create(candidate=candidate)
    financials = getattr(candidate, "financials", None)

    if request.method == "POST":
        p_form = PlacementForm(request.POST, instance=placement)
        f_form = FinancialTransactionForm(request.POST, instance=financials)
        if p_form.is_valid() and f_form.is_valid():
            was_placed = placement.status == Placement.Status.PLACED
            p_obj = p_form.save(commit=False)
            p_obj.updated_by = request.user
            p_obj.save()
            f_form.save()

            log_activity(request.user, "UPDATE", p_obj, f"Placement/financials updated for '{candidate.name}'.")

            if not was_placed and p_obj.status == Placement.Status.PLACED:
                notify_admins(
                    "Candidate Placed",
                    f"{candidate.name} was marked as Placed with {candidate.client_company}.",
                    notification_type="PLACEMENT",
                )

            messages.success(request, f"Placement & financial details updated for '{candidate.name}'.")
            return redirect("candidates:detail", pk=candidate.pk)
    else:
        p_form = PlacementForm(instance=placement)
        f_form = FinancialTransactionForm(instance=financials)

    return render(
        request,
        "placements/form.html",
        {"p_form": p_form, "f_form": f_form, "candidate": candidate},
    )
