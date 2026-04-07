from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views import View
from django.views.generic import ListView, TemplateView
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Notification, UserNotificationPreference
from .serializers import NotificationSerializer, UserNotificationPreferenceSerializer


class NotificationListPageView(LoginRequiredMixin, ListView):
    model = Notification
    template_name = 'notifications/list.html'
    context_object_name = 'notifications'
    paginate_by = 30

    def get_queryset(self):
        qs = Notification.objects.filter(
            recipient=self.request.user
        ).select_related('template').order_by('-created_at')
        tab = self.request.GET.get('tab')
        if tab == 'unread':
            qs = qs.filter(read_at__isnull=True)
        elif tab == 'read':
            qs = qs.filter(read_at__isnull=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from django.db.models import Count, Q
        agg = Notification.objects.filter(recipient=self.request.user).aggregate(
            total=Count('id'),
            unread=Count('id', filter=Q(read_at__isnull=True)),
            read=Count('id', filter=Q(read_at__isnull=False)),
        )
        ctx['unread_count'] = agg['unread']
        ctx['total_count'] = agg['total']
        ctx['read_count'] = agg['read']
        return ctx


class MarkReadView(LoginRequiredMixin, View):
    def post(self, request):
        mark_all = request.POST.get('mark_all')
        notification_ids = request.POST.getlist('notification_ids')

        if mark_all:
            updated = Notification.objects.filter(
                recipient=request.user, read_at__isnull=True
            ).update(status='read', read_at=timezone.now())
            messages.success(request, f'تم تعليم {updated} إشعار كمقروء')
        elif notification_ids:
            updated = Notification.objects.filter(
                recipient=request.user, id__in=notification_ids, read_at__isnull=True
            ).update(status='read', read_at=timezone.now())
            messages.success(request, f'تم تعليم {updated} إشعار كمقروء')

        return redirect('notifications:list')


class NotificationPreferencesPageView(LoginRequiredMixin, TemplateView):
    template_name = 'notifications/preferences.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        pref, _ = UserNotificationPreference.objects.get_or_create(
            user=self.request.user, defaults={'language': 'ar'}
        )
        ctx['preferences'] = pref
        return ctx

    def post(self, request, *args, **kwargs):
        pref, _ = UserNotificationPreference.objects.get_or_create(
            user=request.user, defaults={'language': 'ar'}
        )
        pref.in_app_enabled = request.POST.get('in_app_enabled') == 'on'
        pref.email_enabled = request.POST.get('email_enabled') == 'on'
        pref.sms_enabled = request.POST.get('sms_enabled') == 'on'
        pref.whatsapp_enabled = request.POST.get('whatsapp_enabled') == 'on'
        pref.push_enabled = request.POST.get('push_enabled') == 'on'
        pref.quiet_hours_enabled = request.POST.get('quiet_hours_enabled') == 'on'
        pref.quiet_start = request.POST.get('quiet_start') or None
        pref.quiet_end = request.POST.get('quiet_end') or None
        pref.digest_enabled = request.POST.get('digest_enabled') == 'on'
        pref.digest_time = request.POST.get('digest_time') or None
        pref.language = request.POST.get('language', 'ar')
        pref.save()
        messages.success(request, 'تم حفظ تفضيلات الإشعارات')
        return redirect('notifications:preferences')


# ─── API Views (for AJAX / mobile) ───

class NotificationListAPIView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    module_code = 'notifications'

    def get_queryset(self):
        return (
            Notification.objects.filter(recipient=self.request.user)
            .select_related('template')
            .order_by('-created_at')
        )


@api_view(['POST'])
def mark_read_api_view(request):
    ids = request.data.get('ids')
    single = request.data.get('id')
    if single and not ids:
        ids = [single]
    if not ids:
        return Response({'detail': 'يجب تمرير id أو ids'}, status=status.HTTP_400_BAD_REQUEST)
    qs = Notification.objects.filter(recipient=request.user, id__in=ids)
    updated = qs.filter(read_at__isnull=True).update(
        status='read', read_at=timezone.now()
    )
    return Response({'updated': updated, 'ids': [str(i) for i in ids]})


@api_view(['GET', 'PATCH'])
def notification_preferences_api_view(request):
    pref, _ = UserNotificationPreference.objects.get_or_create(
        user=request.user, defaults={'language': 'ar'}
    )
    if request.method == 'GET':
        return Response(UserNotificationPreferenceSerializer(pref).data)
    ser = UserNotificationPreferenceSerializer(pref, data=request.data, partial=True)
    ser.is_valid(raise_exception=True)
    ser.save()
    return Response(ser.data)
