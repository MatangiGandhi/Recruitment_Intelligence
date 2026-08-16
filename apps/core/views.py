from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


@login_required
def home(request):
    """Landing route: everyone lands on the Executive Dashboard."""
    return redirect("analytics:dashboard")
