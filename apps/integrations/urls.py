from django.urls import path

from . import views


app_name = "integrations"


urlpatterns = [
    path(
        "",
        views.integration_status,
        name="status",
    ),

    path(
        "drive/",
        views.google_drive_files,
        name="google_drive_files",
    ),

    path(
        "forms/",
        views.google_forms_status,
        name="google_forms_status",
    ),

    path(
        "forms/fetch/",
        views.fetch_google_form_submission,
        name="fetch_google_form_submission",
    ),
]