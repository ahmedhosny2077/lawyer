from rest_framework import serializers


class FinancialReportSerializer(serializers.Serializer):
    period = serializers.JSONField(required=False)
    revenue_payments = serializers.FloatField()
    revenue_invoices = serializers.FloatField()
    expenses = serializers.FloatField()
    profit = serializers.FloatField()
    use_invoice_accrual = serializers.BooleanField(required=False, default=False)
    chart = serializers.JSONField()


class CasesReportSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    active = serializers.IntegerField()
    closed = serializers.IntegerField()
    win_rate_percent = serializers.FloatField()
    chart_status = serializers.JSONField()
    chart_types = serializers.JSONField()


class SessionsReportSerializer(serializers.Serializer):
    total_sessions = serializers.IntegerField()
    chart = serializers.JSONField()
    granularity = serializers.ChoiceField(choices=['daily', 'weekly', 'monthly'])


class ClientsReportSerializer(serializers.Serializer):
    total_clients = serializers.IntegerField()
    total_balance = serializers.FloatField()
    chart_status = serializers.JSONField()
    chart_types = serializers.JSONField()


class PerformanceReportSerializer(serializers.Serializer):
    lawyers = serializers.ListField(child=serializers.DictField())
    chart = serializers.JSONField()


class CustomReportSerializer(serializers.Serializer):
    report_type = serializers.ChoiceField(
        choices=['financial', 'cases', 'clients', 'sessions', 'performance'],
        default='financial',
    )
    start = serializers.DateField(required=False, allow_null=True)
    end = serializers.DateField(required=False, allow_null=True)
