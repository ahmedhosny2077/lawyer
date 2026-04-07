from .models import Notification


def notifications(request):
    if not request.user.is_authenticated:
        return {}

    user_notifications = Notification.objects.filter(recipient=request.user)
    unread_count = user_notifications.filter(read_at__isnull=True).count()
    recent = user_notifications.select_related('template').order_by('-created_at')[:5]

    return {
        'unread_notifications_count': unread_count,
        'recent_notifications': recent,
    }
