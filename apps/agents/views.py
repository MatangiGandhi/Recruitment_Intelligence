from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from agents.registry import AGENT_REGISTRY, BATCH_AGENTS, CANDIDATE_SCOPED_AGENTS
from apps.activitylog.utils import log_activity
from apps.candidates.models import Candidate
from apps.core.mixins import role_required
from .models import AgentExecutionLog
from .services import approve_agent_log, reject_agent_log


@login_required
@role_required("ADMIN", "RECRUITER")
def command_center(request):
    logs = AgentExecutionLog.objects.select_related("candidate", "triggered_by", "approved_by").all()

    agent_filter = request.GET.get("agent", "").strip()
    if agent_filter:
        logs = logs.filter(agent_name=agent_filter)

    status_filter = request.GET.get("status", "").strip()
    if status_filter:
        logs = logs.filter(status=status_filter)

    paginator = Paginator(logs, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    pending_count = AgentExecutionLog.objects.filter(status=AgentExecutionLog.Status.PENDING_APPROVAL).count()

    return render(
        request,
        "agents/command_center.html",
        {
            "page_obj": page_obj,
            "agent_choices": AgentExecutionLog.AgentName.choices,
            "status_choices": AgentExecutionLog.Status.choices,
            "agent_filter": agent_filter,
            "status_filter": status_filter,
            "pending_count": pending_count,
            "batch_agents": BATCH_AGENTS,
            "candidate_scoped_agents": CANDIDATE_SCOPED_AGENTS,
            "candidates": Candidate.objects.order_by("name")[:500],
        },
    )


@login_required
@role_required("ADMIN", "RECRUITER")
def run_agent(request, agent_name):
    if request.method != "POST" or agent_name not in AGENT_REGISTRY:
        return redirect("agents:command_center")

    agent = AGENT_REGISTRY[agent_name]
    candidate = None
    candidate_id = request.POST.get("candidate_id")
    if candidate_id:
        candidate = get_object_or_404(Candidate, pk=candidate_id)

    if agent_name in CANDIDATE_SCOPED_AGENTS and candidate is None:
        messages.error(request, "Please select a candidate for this agent.")
        return redirect("agents:command_center")

    kwargs = {}
    if agent_name == "REPORTING":
        kwargs["report_type"] = request.POST.get("report_type", "Recruitment")

    log = agent.run(triggered_by=request.user, candidate=candidate, **kwargs)
    log_activity(request.user, "AGENT_RUN", log, f"Ran {log.get_agent_name_display()}.")

    if log.status == AgentExecutionLog.Status.PENDING_APPROVAL:
        messages.info(request, f"{log.get_agent_name_display()} produced a suggestion awaiting your approval.")
    elif log.status == AgentExecutionLog.Status.FAILED:
        messages.error(request, f"{log.get_agent_name_display()} failed — see the log for details.")
    else:
        messages.success(request, f"{log.get_agent_name_display()} completed.")

    return redirect("agents:command_center")


@login_required
@role_required("ADMIN", "RECRUITER")
def approve_log(request, pk):
    log = get_object_or_404(AgentExecutionLog, pk=pk, status=AgentExecutionLog.Status.PENDING_APPROVAL)
    if request.method == "POST":
        approve_agent_log(log, request.user)
        messages.success(request, "Suggestion approved and applied.")
    return redirect("agents:command_center")


@login_required
@role_required("ADMIN", "RECRUITER")
def reject_log(request, pk):
    log = get_object_or_404(AgentExecutionLog, pk=pk, status=AgentExecutionLog.Status.PENDING_APPROVAL)
    if request.method == "POST":
        reject_agent_log(log, request.user)
        messages.success(request, "Suggestion rejected — no changes applied.")
    return redirect("agents:command_center")
