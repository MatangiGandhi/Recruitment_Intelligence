from django import template

register = template.Library()

STATUS_BADGE_MAP = {
    "PLACED": "success", "NOT_PLACED": "secondary", "IN_PROCESS": "warning text-dark",
    "CV_NOT_WORKED_ON": "dark",
    "RECEIVED_PENDING": "secondary", "REVIEWED": "info text-dark", "SHORTLISTED": "primary", "REJECTED": "danger",
    "SUCCESS": "success", "FAILED": "danger", "PENDING_APPROVAL": "warning text-dark", "APPROVED": "success",
    "SCHEDULED": "primary", "COMPLETED": "success", "CANCELLED": "secondary", "RESCHEDULED": "warning text-dark",
    "ADMIN": "primary", "RECRUITER": "info text-dark", "FREELANCER": "secondary",
    "EXCEL_IMPORT": "secondary", "MANUAL": "primary", "GOOGLE_FORM": "success",
}


@register.filter
def status_badge(value):
    return STATUS_BADGE_MAP.get(value, "secondary")


@register.simple_tag(takes_context=True)
def param_replace(context, **kwargs):
    request = context["request"]
    d = request.GET.copy()
    for k, v in kwargs.items():
        d[k] = v
    d.pop("page", None) if "page" not in kwargs else None
    return d.urlencode()


@register.filter
def get_item(dictionary, key):
    try:
        return dictionary.get(key)
    except AttributeError:
        return None
