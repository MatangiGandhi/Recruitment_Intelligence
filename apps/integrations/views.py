from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from apps.core.mixins import role_required

from services.google_drive_service import (
    get_google_drive_service,
    list_resume_files,
)

from services.google_forms_service import (
    get_google_forms_service,
)


@login_required
@role_required("ADMIN")
def integration_status(request):
    """
    Display the current status of Google Drive and Google Forms
    integrations.

    IMPORTANT:
    External Google APIs are called only when this view is requested.
    Nothing is executed during module import.
    """

    # ============================================================
    # GOOGLE DRIVE
    # ============================================================

    drive = get_google_drive_service()

    try:
        drive_configured = drive.is_configured()
    except Exception:
        drive_configured = False

    drive_files = []

    if drive_configured:
        try:
            drive_files = list_resume_files()
        except Exception:
            drive_files = []

    # ============================================================
    # GOOGLE FORMS
    # ============================================================

    forms = get_google_forms_service()

    try:
        forms_configured = forms.is_configured()
    except Exception:
        forms_configured = False

    # ============================================================
    # CONTEXT
    # ============================================================

    context = {
        "drive_configured": drive_configured,
        "drive_files": drive_files,
        "drive_file_count": len(drive_files),

        "forms_configured": forms_configured,

        "google_integration_mode": getattr(
            settings,
            "GOOGLE_INTEGRATION_MODE",
            "mock",
        ),

        "google_drive_integration_mode": getattr(
            settings,
            "GOOGLE_DRIVE_INTEGRATION_MODE",
            "mock",
        ),

        "google_forms_integration_mode": getattr(
            settings,
            "GOOGLE_FORMS_INTEGRATION_MODE",
            "mock",
        ),
    }

    return render(
        request,
        "integrations/status.html",
        context,
    )


@login_required
@role_required("ADMIN")
def google_drive_files(request):
    """
    Display resumes collected from Google Drive.
    """

    drive = get_google_drive_service()

    files = []
    error = None

    try:
        if not drive.is_configured():
            error = "Google Drive integration is not configured."
        else:
            files = drive.list_resume_files()

    except Exception as exc:
        error = str(exc)

    context = {
        "files": files,
        "error": error,
        "file_count": len(files),
    }

    return render(
        request,
        "integrations/google_drive_files.html",
        context,
    )


@login_required
@role_required("ADMIN")
def google_forms_status(request):
    """
    Display Google Forms integration status.

    No form submission is fetched automatically.
    """

    forms = get_google_forms_service()

    try:
        configured = forms.is_configured()
    except Exception:
        configured = False

    context = {
        "configured": configured,
        "mode": getattr(forms, "mode", "unknown"),
    }

    return render(
        request,
        "integrations/google_forms_status.html",
        context,
    )


@login_required
@role_required("ADMIN")
def fetch_google_form_submission(request):
    """
    Fetch ONE Google Forms submission only when the admin
    explicitly requests it.

    This function is intentionally separate from module import.
    """

    forms = get_google_forms_service()

    submission = None
    error = None

    try:
        if not forms.is_configured():
            error = "Google Forms integration is not configured."
        else:
            submission = forms.fetch_next_submission()

    except Exception as exc:
        error = str(exc)

    context = {
        "submission": submission,
        "error": error,
        "configured": forms.is_configured(),
    }

    return render(
        request,
        "integrations/google_form_submission.html",
        context,
    )