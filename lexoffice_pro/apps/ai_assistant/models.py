import uuid

from django.conf import settings
from django.db import models


class AIConversation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ai_conversations',
        verbose_name='المستخدم',
    )
    title = models.CharField(max_length=255, blank=True, verbose_name='العنوان')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخر تحديث')

    class Meta:
        verbose_name = 'محادثة ذكية'
        verbose_name_plural = 'محادثات ذكية'
        ordering = ['-updated_at']

    def __str__(self):
        return self.title or str(self.id)


class AIMessage(models.Model):
    ROLE_CHOICES = [
        ('user', 'مستخدم'),
        ('assistant', 'مساعد'),
        ('system', 'نظام'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(
        AIConversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='المحادثة',
    )
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, verbose_name='الدور')
    content = models.TextField(verbose_name='المحتوى')
    tokens_used = models.PositiveIntegerField(default=0, verbose_name='الرموز المستخدمة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='التاريخ')

    class Meta:
        verbose_name = 'رسالة'
        verbose_name_plural = 'الرسائل'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.get_role_display()}: {self.content[:40]}'


class AIUsageLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ai_usage_logs',
        verbose_name='المستخدم',
    )
    model_used = models.CharField(max_length=80, verbose_name='النموذج')
    tokens_input = models.PositiveIntegerField(default=0, verbose_name='رموز الإدخال')
    tokens_output = models.PositiveIntegerField(default=0, verbose_name='رموز الإخراج')
    cost = models.DecimalField(max_digits=12, decimal_places=6, default=0, verbose_name='التكلفة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='التاريخ')

    class Meta:
        verbose_name = 'سجل استخدام الذكاء الاصطناعي'
        verbose_name_plural = 'سجلات الاستخدام'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user_id} — {self.model_used}'
