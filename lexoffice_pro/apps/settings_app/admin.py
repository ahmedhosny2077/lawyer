from django.contrib import admin

from .models import ActivityLog, CaseCategory, CourtList, InvoiceTemplate, Lawyer, OfficeSettings, SessionType


@admin.register(OfficeSettings)
class OfficeSettingsAdmin(admin.ModelAdmin):
    list_display = ('office_name', 'phone', 'email', 'currency', 'default_language', 'updated_at')

    def has_add_permission(self, request):
        if OfficeSettings.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(InvoiceTemplate)
class InvoiceTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_default')
    list_filter = ('is_default',)


@admin.register(CourtList)
class CourtListAdmin(admin.ModelAdmin):
    list_display = ('name', 'court_type', 'phone', 'is_active')
    list_filter = ('court_type', 'is_active')
    search_fields = ('name', 'address', 'phone')


@admin.register(Lawyer)
class LawyerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'specialization', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'phone', 'email', 'specialization')


@admin.register(CaseCategory)
class CaseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'color', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(SessionType)
class SessionTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'model_name', 'object_repr', 'created_at')
    list_filter = ('action', 'model_name')
    search_fields = ('object_repr', 'details')
    readonly_fields = ('id', 'user', 'action', 'model_name', 'object_repr', 'details', 'ip_address', 'created_at')
    date_hierarchy = 'created_at'
