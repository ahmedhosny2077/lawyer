from django.contrib import admin

from .models import Case, CaseUpdate


class CaseUpdateInline(admin.TabularInline):
    model = CaseUpdate
    extra = 0
    readonly_fields = ('update_date',)
    autocomplete_fields = ('created_by',)


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = (
        'case_number',
        'title',
        'case_type',
        'status',
        'priority',
        'client',
        'lead_lawyer',
        'opening_date',
        'next_session_date',
    )
    list_filter = ('status', 'case_type', 'priority', 'court_type', 'fee_type')
    search_fields = (
        'case_number',
        'title',
        'court_case_number',
        'opponent_name',
        'client__first_name',
        'client__last_name',
        'client__company_name',
    )
    readonly_fields = ('case_number', 'opening_date', 'created_at', 'updated_at')
    autocomplete_fields = ('client', 'lead_lawyer', 'created_by')
    filter_horizontal = ('team_members',)
    inlines = (CaseUpdateInline,)
    date_hierarchy = 'created_at'


@admin.register(CaseUpdate)
class CaseUpdateAdmin(admin.ModelAdmin):
    list_display = ('case', 'update_date', 'is_important', 'created_by')
    list_filter = ('is_important', 'update_date')
    search_fields = ('update_text', 'case__case_number', 'case__title')
    readonly_fields = ('update_date',)
    autocomplete_fields = ('case', 'created_by')
