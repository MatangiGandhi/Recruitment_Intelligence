from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from apps.core.mixins import role_required
from .models import ActivityLog


@login_required
@role_required("ADMIN")
def activity_log_list(request):
    logs = ActivityLog.objects.select_related("user").all()

    action = request.GET.get("action", "").strip()
    if action:
        logs = logs.filter(action=action)

    q = request.GET.get("q", "").strip()
    if q:
        logs = logs.filter(object_repr__icontains=q)

    paginator = Paginator(logs, 25)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "activitylog/list.html",
        {
            "page_obj": page_obj,
            "action_choices": ActivityLog.Action.choices,
            "current_action": action,
            "q": q,
        },
    )
