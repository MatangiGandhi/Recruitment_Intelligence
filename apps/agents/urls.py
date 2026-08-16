from django.urls import path
from . import views

app_name = "agents"

urlpatterns = [
    path("", views.command_center, name="command_center"),
    path("run/<str:agent_name>/", views.run_agent, name="run_agent"),
    path("approve/<int:pk>/", views.approve_log, name="approve_log"),
    path("reject/<int:pk>/", views.reject_log, name="reject_log"),
]