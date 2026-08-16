"""Single entry point every app uses to write an audit trail entry."""


def log_activity(user, action, obj=None, description=""):
    from .models import ActivityLog

    model_name = obj.__class__.__name__ if obj is not None else ""
    object_repr = str(obj) if obj is not None else ""

    return ActivityLog.objects.create(
        user=user if (user is not None and getattr(user, "is_authenticated", True)) else None,
        action=action,
        model_name=model_name,
        object_repr=object_repr[:255],
        description=description,
    )
