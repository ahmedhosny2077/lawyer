import uuid

from django.conf import settings
from django.db import models


class CalendarEvent(models.Model):
    EVENT_TYPE_CHOICES = [
        ('session', 'جلسة'),
        ('meeting', 'اجتماع'),
        ('deadline', 'موعد نهائي'),
        ('reminder', 'تذكير'),
        ('personal', 'شخصي'),
        ('other', 'أخرى'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, verbose_name='العنوان')
    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPE_CHOICES,
        verbose_name='نوع الحدث',
    )
    start_datetime = models.DateTimeField(verbose_name='بداية الحدث')
    end_datetime = models.DateTimeField(verbose_name='نهاية الحدث', null=True, blank=True)
    all_day = models.BooleanField(default=False, verbose_name='طوال اليوم')
    description = models.TextField(blank=True, verbose_name='الوصف')
    location = models.CharField(max_length=255, blank=True, verbose_name='المكان')
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='calendar_events',
        verbose_name='القضية',
    )
    client = models.ForeignKey(
        'clients.Client',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='calendar_events',
        verbose_name='العميل',
    )
    color = models.CharField(max_length=20, blank=True, verbose_name='اللون')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_calendar_events',
        verbose_name='أنشئ بواسطة',
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='calendar_event_attendance',
        verbose_name='الحضور',
    )
    is_recurring = models.BooleanField(default=False, verbose_name='متكرر')
    recurrence_rule = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='قاعدة التكرار',
        help_text='مثال: تنسيق iCal RRULE أو وصف نصي بسيط',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        ordering = ['start_datetime']
        verbose_name = 'حدث تقويم'
        verbose_name_plural = 'أحداث التقويم'
        indexes = [
            models.Index(fields=['start_datetime'], name='idx_calevent_start'),
            models.Index(fields=['event_type'], name='idx_calevent_type'),
            models.Index(fields=['created_by', 'start_datetime'], name='idx_calevent_user_start'),
        ]

    def __str__(self):
        return self.title


class Reminder(models.Model):
    event = models.ForeignKey(
        CalendarEvent,
        on_delete=models.CASCADE,
        related_name='reminders',
        verbose_name='الحدث',
    )
    remind_before_minutes = models.PositiveIntegerField(default=60, verbose_name='التذكير قبل (دقيقة)')
    remind_at = models.DateTimeField(verbose_name='وقت التذكير')
    is_sent = models.BooleanField(default=False, verbose_name='تم الإرسال')

    class Meta:
        ordering = ['remind_at']
        verbose_name = 'تذكير'
        verbose_name_plural = 'التذكيرات'

    def __str__(self):
        return f"{self.event.title} — {self.remind_at}"


class Holiday(models.Model):
    name = models.CharField(max_length=255, verbose_name='اسم العطلة')
    date = models.DateField(verbose_name='التاريخ')
    is_recurring_yearly = models.BooleanField(default=False, verbose_name='تكرار سنوي')

    class Meta:
        ordering = ['date']
        verbose_name = 'عطلة'
        verbose_name_plural = 'العطلات'

    def __str__(self):
        return f"{self.name} ({self.date})"
