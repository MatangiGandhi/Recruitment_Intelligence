"""
Role-based access control (RBAC) helpers used across every app.

Roles come from apps.accounts.models.User.Role:
    ADMIN      - full access
    RECRUITER  - internal recruiter: candidate/workflow/placement management
    FREELANCER - freelancer HR: view assigned candidates + limited updates
"""
from functools import wraps

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Class-based-view mixin: set `allowed_roles = ["ADMIN", "RECRUITER"]`."""

    allowed_roles = ()
    raise_exception = False

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return user.role in self.allowed_roles

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        raise PermissionDenied("You do not have permission to access this page.")


def role_required(*roles):
    """Function-based-view decorator equivalent of RoleRequiredMixin."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("accounts:login")
            if request.user.is_superuser or request.user.role in roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied("You do not have permission to access this page.")

        return _wrapped

    return decorator


def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.role == "ADMIN")


def is_admin_or_recruiter(user):
    return user.is_authenticated and (user.is_superuser or user.role in ("ADMIN", "RECRUITER"))
