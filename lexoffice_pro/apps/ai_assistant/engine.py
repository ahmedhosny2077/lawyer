from __future__ import annotations

from typing import Any

from django.conf import settings

from . import prompts


class AIEngine:
    """واجهة OpenAI لمهام المساعد القانوني."""

    def __init__(self, model: str | None = None):
        self.model = model or getattr(settings, 'OPENAI_CHAT_MODEL', 'gpt-4o-mini')
        self._client = None

    @property
    def client(self):
        key = getattr(settings, 'OPENAI_API_KEY', '') or None
        if not key:
            return None
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI(api_key=key)
        return self._client

    def _complete(self, system: str, user: str) -> tuple[str, int, int]:
        c = self.client
        if not c:
            return ('لم يُضبط مفتاح OpenAI. أضف OPENAI_API_KEY في البيئة.', 0, 0)
        resp = c.chat.completions.create(
            model=self.model,
            messages=[
                {'role': 'system', 'content': system},
                {'role': 'user', 'content': user},
            ],
            temperature=0.3,
        )
        choice = resp.choices[0].message
        text = (choice.content or '').strip()
        u = getattr(resp.usage, 'prompt_tokens', 0) or 0
        v = getattr(resp.usage, 'completion_tokens', 0) or 0
        return text, u, v

    def chat(self, messages: list[dict[str, str]], system_prompt: str | None = None) -> tuple[str, int, int]:
        """محادثة متعددة الرسائل: كل عنصر {role, content}."""
        c = self.client
        if not c:
            return ('لم يُضبط مفتاح OpenAI.', 0, 0)
        sys_msg = system_prompt or prompts.CONSULTATION_SYSTEM
        api_messages = [{'role': 'system', 'content': sys_msg}]
        for m in messages:
            if m.get('role') in ('user', 'assistant', 'system') and m.get('content'):
                api_messages.append({'role': m['role'], 'content': m['content']})
        resp = c.chat.completions.create(
            model=self.model,
            messages=api_messages,
            temperature=0.4,
        )
        text = (resp.choices[0].message.content or '').strip()
        u = getattr(resp.usage, 'prompt_tokens', 0) or 0
        v = getattr(resp.usage, 'completion_tokens', 0) or 0
        return text, u, v

    def summarize_case(self, case_text: str) -> tuple[str, int, int]:
        user = prompts.USER_CASE_SUMMARY.format(case_text=case_text[:12000])
        return self._complete(prompts.CASE_SUMMARY_SYSTEM, user)

    def draft_legal_document(self, doc_type: str, context: str) -> tuple[str, int, int]:
        user = prompts.USER_DOCUMENT_DRAFT.format(doc_type=doc_type, context=context[:10000])
        return self._complete(prompts.DOCUMENT_DRAFTING_SYSTEM, user)

    def search_legal_info(self, query: str) -> tuple[str, int, int]:
        user = prompts.USER_LEGAL_RESEARCH.format(query=query[:4000])
        return self._complete(prompts.LEGAL_RESEARCH_SYSTEM, user)
