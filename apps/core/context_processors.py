"""
Injects the role-aware sidebar navigation + unread notification count
into every template's context.
"""

NAV_ITEMS = [
    {"label": "Executive Dashboard", "url": "analytics:dashboard", "icon": "grid", "roles": ("ADMIN", "RECRUITER", "FREELANCER")},
    {"label": "Candidates", "url": "candidates:list", "icon": "users", "roles": ("ADMIN", "RECRUITER", "FREELANCER")},
    {"label": "Freelancer HRs", "url": "freelancers:list", "icon": "user-check", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Client Companies", "url": "clients:list", "icon": "briefcase", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Job Roles", "url": "jobs:list", "icon": "list", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Interviews", "url": "workflow:interview_list", "icon": "calendar", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Follow-ups", "url": "workflow:followup_list", "icon": "phone-call", "roles": ("ADMIN", "RECRUITER", "FREELANCER")},
    {"label": "Placement & Financials", "url": "placements:list", "icon": "dollar-sign", "roles": ("ADMIN", "RECRUITER")},
    {"label": "AI Agent Command Center", "url": "agents:command_center", "icon": "cpu", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Recruitment Analytics", "url": "analytics:analytics", "icon": "bar-chart-2", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Reports", "url": "analytics:reports", "icon": "file-text", "roles": ("ADMIN", "RECRUITER")},
    {"label": "Google Forms / Drive", "url": "integrations:status", "icon": "link", "roles": ("ADMIN",)},
    {"label": "Notifications", "url": "notifications:list", "icon": "bell", "roles": ("ADMIN", "RECRUITER", "FREELANCER")},
    {"label": "Activity Logs", "url": "activitylog:list", "icon": "activity", "roles": ("ADMIN",)},
    {"label": "Settings", "url": "accounts:settings", "icon": "settings", "roles": ("ADMIN", "RECRUITER", "FREELANCER")},
]


def navigation_context(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {}

    role = "ADMIN" if user.is_superuser else getattr(user, "role", "FREELANCER")
    visible_nav = [item for item in NAV_ITEMS if role in item["roles"]]

    unread_count = 0
    try:
        unread_count = user.notifications.filter(is_read=False).count()
    except Exception:
        pass

    return {
        "nav_items": visible_nav,
        "current_role": role,
        "unread_notification_count": unread_count,
    }
