from django.urls import path

from . import views

app_name = 'ai_assistant'

urlpatterns = [
    path('', views.ChatView.as_view(), name='chat'),
    path('c/<uuid:conversation_id>/', views.ChatView.as_view(), name='chat_conversation'),
    path('history/', views.ChatHistoryView.as_view(), name='history'),
    path('api/send/', views.send_message_api, name='send_message'),
]
