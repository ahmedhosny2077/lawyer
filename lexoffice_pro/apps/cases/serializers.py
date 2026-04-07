from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Case, CaseUpdate

User = get_user_model()


class CaseUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseUpdate
        fields = (
            'id', 'case', 'update_text', 'update_date',
            'created_by', 'is_important',
        )
        read_only_fields = ('id', 'update_date', 'created_by')


class CaseSerializer(serializers.ModelSerializer):
    updates = CaseUpdateSerializer(many=True, read_only=True)

    class Meta:
        model = Case
        fields = (
            'id', 'case_number', 'court_auto_number', 'court_case_number', 'case_year',
            'title', 'case_type', 'status', 'priority',
            'client', 'opponent_name', 'opponent_lawyer',
            'court_type', 'court_name', 'court_circuit', 'judge_name',
            'case_value', 'agreed_fee', 'fee_type', 'hourly_rate',
            'filing_date', 'opening_date', 'closing_date', 'next_session_date',
            'lead_lawyer', 'office_lawyer', 'case_category', 'court_ref',
            'team_members', 'description', 'internal_notes', 'outcome', 'tags',
            'created_at', 'updated_at', 'created_by', 'updates',
        )
        read_only_fields = (
            'id', 'case_number', 'opening_date',
            'created_at', 'updated_at', 'created_by',
        )

    def create(self, validated_data):
        team_members = validated_data.pop('team_members', serializers.empty)
        request = self.context.get('request')
        if request and getattr(request, 'user', None) and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        case = Case.objects.create(**validated_data)
        if team_members is not serializers.empty:
            case.team_members.set(team_members)
        return case

    def update(self, instance, validated_data):
        team_members = validated_data.pop('team_members', serializers.empty)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        if team_members is not serializers.empty:
            instance.team_members.set(team_members)
        return instance
