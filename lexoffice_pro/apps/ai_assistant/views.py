import json
import logging

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.views.generic import ListView, TemplateView

from .engine import AIEngine
from .models import AIConversation, AIMessage, AIUsageLog

logger = logging.getLogger(__name__)


class ChatView(LoginRequiredMixin, TemplateView):
    template_name = 'ai_assistant/chat.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        cid = self.kwargs.get('conversation_id')
        if cid:
            conv = get_object_or_404(AIConversation, pk=cid, user=self.request.user)
            ctx['conversation'] = conv
            ctx['messages'] = list(conv.messages.order_by('created_at'))
        else:
            ctx['conversation'] = None
            ctx['messages'] = []
        ctx['page_title'] = 'المساعد الذكي'
        ctx['conversations'] = (
            AIConversation.objects
            .filter(user=self.request.user)
            .order_by('-updated_at')[:30]
        )
        return ctx


class ChatHistoryView(LoginRequiredMixin, ListView):
    model = AIConversation
    template_name = 'ai_assistant/chat_history.html'
    context_object_name = 'conversations'
    paginate_by = 20

    def get_queryset(self):
        return AIConversation.objects.filter(user=self.request.user).order_by('-updated_at')


@login_required
@require_POST
def send_message_api(request):
    """نقطة AJAX لإرسال رسالة وإرجاع رد المساعد."""
    try:
        body = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'error': 'صيغة البيانات غير صحيحة.'}, status=400)

    text = (body.get('message') or '').strip()
    conversation_id = body.get('conversation_id')
    if not text:
        return JsonResponse({'ok': False, 'error': 'الرسالة فارغة.'}, status=400)

    if conversation_id:
        conv = get_object_or_404(AIConversation, pk=conversation_id, user=request.user)
    else:
        conv = AIConversation.objects.create(user=request.user, title=text[:80])

    AIMessage.objects.create(conversation=conv, role='user', content=text)

    history = []
    for m in conv.messages.order_by('created_at'):
        if m.role in ('user', 'assistant'):
            history.append({'role': m.role, 'content': m.content})

    try:
        engine = AIEngine()
        reply, tin, tout = engine.chat(history)
    except Exception as exc:
        logger.exception('AI Engine error')
        error_name = type(exc).__name__
        error_str = str(exc)
        if 'AuthenticationError' in error_name or '401' in error_str:
            friendly = 'مفتاح OpenAI غير صحيح. يرجى تحديثه في إعدادات البيئة (.env).'
        elif 'insufficient_quota' in error_str:
            friendly = 'رصيد حساب OpenAI منتهي. يرجى شحن الرصيد من لوحة تحكم OpenAI (platform.openai.com/account/billing).'
        elif 'RateLimitError' in error_name or '429' in error_str:
            friendly = 'تم تجاوز حد الاستخدام المؤقت في OpenAI. يرجى المحاولة بعد دقيقة.'
        elif 'APIConnectionError' in error_name:
            friendly = 'لا يمكن الاتصال بخوادم OpenAI. تحقق من اتصال الإنترنت.'
        else:
            friendly = f'حدث خطأ أثناء معالجة طلبك: {error_name}'

        AIMessage.objects.create(
            conversation=conv, role='assistant',
            content=friendly, tokens_used=0,
        )
        conv.save()
        return JsonResponse({
            'ok': True,
            'conversation_id': str(conv.id),
            'reply': friendly,
        })

    AIMessage.objects.create(
        conversation=conv, role='assistant',
        content=reply, tokens_used=tin + tout,
    )
    AIUsageLog.objects.create(
        user=request.user,
        model_used=engine.model,
        tokens_input=tin,
        tokens_output=tout,
        cost=0,
    )
    conv.save()

    return JsonResponse({
        'ok': True,
        'conversation_id': str(conv.id),
        'reply': reply,
    })
