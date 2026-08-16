from django.apps import AppConfig


class PlacementsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.placements"
    label = "placements"
    verbose_name = "Placement & Financial Tracking"

    def ready(self):
        from . import signals  # noqa: F401
