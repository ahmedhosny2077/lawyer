from rest_framework import serializers

from .models import AIConversation, AIMessage, AIUsageLog


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        fields = ('id', 'role', 'content', 'tokens_used', 'created_at')
        read_only_fields = fields


class AIConversationSerializer(serializers.ModelSerializer):
    messages = AIMessageSerializer(many=True, read_only=True)

    class Meta:
        model = AIConversation
        fields = ('id', 'title', 'created_at', 'updated_at', 'messages')
        read_only_fields = ('id', 'created_at', 'updated_at', 'messages')


class AIConversationListSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIConversation
        fields = ('id', 'title', 'created_at', 'updated_at')


class AIUsageLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIUsageLog
        fields = ('id', 'model_used', 'tokens_input', 'tokens_output', 'cost', 'created_at')
        read_only_fields = fields
