from django.urls import path
from . import views

app_name = "workflow"

urlpatterns = [
    path("interviews/", views.interview_list, name="interview_list"),
    path("interviews/add/", views.interview_create, name="interview_create"),
    path("interviews/<int:pk>/edit/", views.interview_update, name="interview_update"),
    path("interviews/<int:pk>/delete/", views.interview_delete, name="interview_delete"),

    path("followups/", views.followup_list, name="followup_list"),
    path("followups/add/", views.followup_create, name="followup_create"),
]
