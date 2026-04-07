from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from .forms import ClientAdminForm
from .models import Client, ClientContact
from .resources import ClientResource


class ClientContactInline(admin.TabularInline):
    model = ClientContact
    extra = 0


@admin.register(Client)
class ClientAdmin(ImportExportModelAdmin):
    form = ClientAdminForm
    resource_classes = [ClientResource]
    list_display = (
        'client_number',
        'client_type',
        'full_name_display',
        'phone',
        'email',
        'status',
        'balance',
        'assigned_lawyer',
        'created_at',
    )
    list_filter = ('client_type', 'status', 'country', 'assigned_lawyer')
    search_fields = (
        'client_number',
        'first_name',
        'last_name',
        'company_name',
        'phone',
        'email',
        'national_id',
    )
    autocomplete_fields = ('assigned_lawyer', 'created_by')
    inlines = (ClientContactInline,)

    def get_readonly_fields(self, request, obj=None):
        base = ('created_at', 'updated_at')
        if obj:
            return ('id', 'client_number', *base)
        return base

    def get_fieldsets(self, request, obj=None):
        header_fields = ('id', 'client_number', 'client_type', 'status') if obj else ('client_type', 'status')
        return (
            (None, {'fields': header_fields}),
            (
                'بيانات الفرد / الشركة',
                {
                    'fields': (
                        'first_name',
                        'last_name',
                        'national_id',
                        'company_name',
                        'commercial_register',
                        'tax_number',
                    )
                },
            ),
            (
                'التواصل والعنوان',
                {
                    'fields': (
                        'email',
                        'phone',
                        'phone_secondary',
                        'whatsapp',
                        'country',
                        'governorate',
                        'area',
                        'address_details',
                    )
                },
            ),
            (
                'مالي وإداري',
                {
                    'fields': (
                        'balance',
                        'credit_limit',
                        'assigned_lawyer',
                        'created_by',
                        'tags',
                        'notes',
                    )
                },
            ),
            ('تواريخ', {'fields': ('created_at', 'updated_at')}),
        )

    @admin.display(description='الاسم / الجهة')
    def full_name_display(self, obj):
        return obj.full_name


@admin.register(ClientContact)
class ClientContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'position', 'phone', 'email', 'is_primary')
    list_filter = ('is_primary',)
    search_fields = ('name', 'phone', 'email', 'client__client_number', 'client__first_name', 'client__last_name')
    autocomplete_fields = ('client',)
