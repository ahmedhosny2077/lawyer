from import_export import resources
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget

from apps.accounts.models import User

from .models import Client


class ClientResource(resources.ModelResource):
    assigned_lawyer = Field(
        column_name='assigned_lawyer',
        attribute='assigned_lawyer',
        widget=ForeignKeyWidget(User, 'pk'),
    )
    created_by = Field(
        column_name='created_by',
        attribute='created_by',
        widget=ForeignKeyWidget(User, 'pk'),
    )

    class Meta:
        model = Client
        import_id_fields = ('client_number',)
        exclude = ('id', 'created_at', 'updated_at')
        skip_unchanged = True
        report_skipped = True
