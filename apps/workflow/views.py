from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from apps.activitylog.utils import log_activity
from apps.candidates.views import visible_candidates_for
from apps.core.mixins import role_required
from .forms import FollowUpForm, InterviewForm
from .models import FollowUp, Interview

from datetime import timedelta
from django.utils import timezone

from apps.candidates.models import Candidate
from apps.placements.models import Placement

# ----------------------------- Interviews -----------------------------


@login_required
@role_required("ADMIN", "RECRUITER")
def interview_list(request):
    qs = Interview.objects.select_related("candidate").all()
    status = request.GET.get("status", "").strip()
    if status:
        qs = qs.filter(status=status)
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(candidate__name__icontains=q)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "workflow/interview_list.html",
        {"page_obj": page_obj, "status_choices": Interview.Status.choices, "status": status, "q": q},
    )


@login_required
@role_required("ADMIN", "RECRUITER")
def interview_create(request):
    if request.method == "POST":
        form = InterviewForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.save()
            log_activity(request.user, "CREATE", obj, f"Interview scheduled for '{obj.candidate.name}'.")
            messages.success(request, "Interview scheduled.")
            return redirect("workflow:interview_list")
    else:
        initial = {}
        candidate_id = request.GET.get("candidate")
        if candidate_id:
            initial["candidate"] = candidate_id
        form = InterviewForm(initial=initial)
    return render(request, "workflow/interview_form.html", {"form": form, "title": "Schedule Interview"})


@login_required
@role_required("ADMIN", "RECRUITER")
def interview_update(request, pk):
    interview = get_object_or_404(Interview, pk=pk)
    if request.method == "POST":
        form = InterviewForm(request.POST, instance=interview)
        if form.is_valid():
            obj = form.save()
            log_activity(request.user, "UPDATE", obj, f"Interview for '{obj.candidate.name}' updated.")
            messages.success(request, "Interview updated.")
            return redirect("workflow:interview_list")
    else:
        form = InterviewForm(instance=interview)
    return render(request, "workflow/interview_form.html", {"form": form, "title": "Edit Interview"})


@login_required
@role_required("ADMIN", "RECRUITER")
def interview_delete(request, pk):
    interview = get_object_or_404(Interview, pk=pk)
    if request.method == "POST":
        log_activity(request.user, "DELETE", interview, f"Interview for '{interview.candidate.name}' deleted.")
        interview.delete()
        messages.success(request, "Interview deleted.")
        return redirect("workflow:interview_list")
    return render(request, "workflow/confirm_delete.html", {"object": interview, "back_url": "workflow:interview_list"})


# ----------------------------- Follow-ups -----------------------------
@login_required
def followup_list(request):
    visible_ids = visible_candidates_for(request.user).values_list("id", flat=True)
    qs = FollowUp.objects.select_related("candidate").filter(candidate_id__in=visible_ids)
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(candidate__name__icontains=q)
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "workflow/followup_list.html", {"page_obj": page_obj, "q": q})


@login_required
def followup_create(request):
    if request.method == "POST":
        form = FollowUpForm(request.POST)
        if form.is_valid():
            candidate = form.cleaned_data["candidate"]
            if candidate not in visible_candidates_for(request.user):
                messages.error(request, "You can only log follow-ups for candidates assigned to you.")
                return redirect("workflow:followup_list")
            obj = form.save(commit=False)
            obj.contacted_by = request.user
            obj.save()
            log_activity(request.user, "CREATE", obj, f"Follow-up logged for '{obj.candidate.name}'.")
            messages.success(request, "Follow-up logged.")
            return redirect("workflow:followup_list")
    else:
        form = FollowUpForm()
        form.fields["candidate"].queryset = visible_candidates_for(request.user)
        candidate_id = request.GET.get("candidate")
        if candidate_id:
            form.initial["candidate"] = candidate_id
    return render(request, "workflow/followup_form.html", {"form": form, "title": "Log Follow-up"})
