from django.conf import settings as dj_settings
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView, LogoutView
from django.db import connection
from django.shortcuts import redirect, render

from apps.activitylog.utils import log_activity
from .forms import ProfileForm, StyledAuthenticationForm


class PlatformLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        log_activity(self.request.user, "LOGIN", self.request.user, "User logged in.")
        return response


class PlatformLogoutView(LogoutView):
    next_page = "accounts:login"


@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            log_activity(request.user, "UPDATE", request.user, "Profile updated.")
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})


@login_required
def account_settings(request):
    password_form = PasswordChangeForm(user=request.user)
    if request.method == "POST":
        password_form = PasswordChangeForm(user=request.user, data=request.POST)
        if password_form.is_valid():
            user = password_form.save()
            update_session_auth_hash(request, user)
            log_activity(request.user, "UPDATE", request.user, "Password changed.")
            messages.success(request, "Password changed successfully.")
            return redirect("accounts:settings")

    system_info = {
        "db_engine": "Microsoft SQL Server" if dj_settings.DB_ENGINE == "mssql" else "SQLite (local demo)",
        "db_vendor": connection.vendor,
        "google_integration_mode": dj_settings.GOOGLE_INTEGRATION_MODE,
        "ai_agent_mode": dj_settings.AI_AGENT_MODE,
        "ai_auto_approve": dj_settings.AI_AGENT_AUTO_APPROVE,
    }
    return render(
        request,
        "accounts/settings.html",
        {"password_form": password_form, "system_info": system_info},
    )
