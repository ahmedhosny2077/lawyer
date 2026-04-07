from django.urls import path

from . import consumers

websocket_urlpatterns = [
    path('ws/ai/chat/<uuid:conversation_id>/', consumers.AIChatConsumer.as_asgi(), name='ai_chat_ws'),
]
