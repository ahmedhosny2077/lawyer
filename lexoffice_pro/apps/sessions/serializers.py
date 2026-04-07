from rest_framework import serializers

from .models import CourtSession


class CourtSessionSerializer(serializers.ModelSerializer):
    session_type_display = serializers.CharField(source='get_session_type_display', read_only=True)
    result_display = serializers.CharField(source='get_result_display', read_only=True)

    class Meta:
        model = CourtSession
        fields = [
            'id',
            'case',
            'session_number',
            'session_type',
            'session_type_display',
            'scheduled_date',
            'scheduled_time',
            'actual_date',
            'court_name',
            'court_room',
            'judge_name',
            'result',
            'result_display',
            'next_session_date',
            'notes',
            'ruling_details',
            'attending_lawyer',
            'office_lawyer',
            'reminder_sent',
            'reminder_sent_levels',
            'reminder_days_before',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'reminder_sent', 'reminder_sent_levels', 'created_at', 'updated_at']
