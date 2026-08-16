from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("candidates/", include("apps.candidates.urls")),
    path("freelancers/", include("apps.freelancers.urls")),
    path("clients/", include("apps.clients.urls")),
    path("jobs/", include("apps.jobs.urls")),
    path("workflow/", include("apps.workflow.urls")),
    path("placements/", include("apps.placements.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("agents/", include(("apps.agents.urls", "agents"), namespace="agents")),
    path("integrations/", include("apps.integrations.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("activity-logs/", include("apps.activitylog.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
