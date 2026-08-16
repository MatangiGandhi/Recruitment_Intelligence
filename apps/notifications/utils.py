"""Helpers to raise a notification for one user or every Admin."""


def notify_user(user, title, message="", notification_type="GENERAL", link=""):
    from .models import Notification

    return Notification.objects.create(
        recipient=user, title=title, message=message, notification_type=notification_type, link=link
    )


def notify_admins(title, message="", notification_type="GENERAL", link=""):
    from apps.accounts.models import User
    from .models import Notification

    admins = User.objects.filter(role=User.Role.ADMIN)
    Notification.objects.bulk_create(
        [
            Notification(
                recipient=admin,
                title=title,
                message=message,
                notification_type=notification_type,
                link=link,
            )
            for admin in admins
        ]
    )
