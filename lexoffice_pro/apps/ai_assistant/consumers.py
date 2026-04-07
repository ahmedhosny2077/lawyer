import json

from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings


class AIChatConsumer(AsyncWebsocketConsumer):
    """بث تدريجي لردود المساعد عبر WebSocket."""

    async def connect(self):
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4401)
            return
        self.conversation_id = self.scope['url_route']['kwargs'].get('conversation_id')
        await self.accept()

    async def receive(self, text_data=None, bytes_data=None):
        if not text_data:
            return
        user = self.scope.get('user')
        if not user or not user.is_authenticated:
            await self.close(code=4401)
            return
        try:
            payload = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({'error': 'invalid_json'}))
            return
        message = (payload.get('message') or '').strip()
        if not message:
            await self.send(text_data=json.dumps({'error': 'empty_message'}))
            return
        key = getattr(settings, 'OPENAI_API_KEY', '')
        if not key:
            await self.send(
                text_data=json.dumps(
                    {'chunk': '', 'done': True, 'error': 'OPENAI_API_KEY غير مضبوط'}
                )
            )
            return
        from openai import AsyncOpenAI

        model = getattr(settings, 'OPENAI_CHAT_MODEL', 'gpt-4o-mini')
        client = AsyncOpenAI(api_key=key)
        stream = await client.chat.completions.create(
            model=model,
            messages=[
                {'role': 'system', 'content': 'أنت مساعد قانوني داخل مكتب محاماة. أجب بالعربية بوضوح.'},
                {'role': 'user', 'content': message},
            ],
            stream=True,
            temperature=0.4,
        )
        async for event in stream:
            delta = event.choices[0].delta
            if delta and delta.content:
                await self.send(text_data=json.dumps({'chunk': delta.content, 'done': False}))
        await self.send(text_data=json.dumps({'chunk': '', 'done': True}))
