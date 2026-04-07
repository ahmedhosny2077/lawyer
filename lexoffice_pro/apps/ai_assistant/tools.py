"""أدوات متوافقة مع LangChain لاستدعاء بيانات النظام."""

from __future__ import annotations

from typing import Any

from langchain_core.tools import tool


@tool
def search_cases(query: str) -> str:
    """يبحث في قضايا المكتب الداخلية حسب كلمة في العنوان."""
    from apps.cases.models import Case

    qs = Case.objects.filter(title__icontains=query[:200])[:8]
    if not qs:
        return 'لا توجد قضايا مطابقة لهذا البحث.'
    lines = [f'- {c.case_number}: {c.title} ({c.get_status_display()})' for c in qs]
    return '\n'.join(lines)


@tool
def summarize_document(text_excerpt: str) -> str:
    """يلخص مقتطفاً نصياً من مستند قانوني."""
    from django.conf import settings

    if not getattr(settings, 'OPENAI_API_KEY', ''):
        return 'مفتاح OpenAI غير مضبوط؛ تعذر تلخيص النص آلياً.'
    from .engine import AIEngine

    engine = AIEngine()
    summary, _, _ = engine.summarize_case(f'نص مستند للتلخيص:\n{text_excerpt[:8000]}')
    return summary


@tool
def draft_legal_document(doc_type: str, facts: str) -> str:
    """يصيغ مسودة مستند قانوني حسب نوع المستند ووقائع مختصرة."""
    from django.conf import settings

    if not getattr(settings, 'OPENAI_API_KEY', ''):
        return 'مفتاح OpenAI غير مضبوط.'
    from .engine import AIEngine

    engine = AIEngine()
    draft, _, _ = engine.draft_legal_document(doc_type, facts)
    return draft


def get_default_tools() -> list[Any]:
    return [search_cases, summarize_document, draft_legal_document]
