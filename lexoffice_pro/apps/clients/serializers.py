from rest_framework import serializers

from .models import Client, ClientContact


class ClientContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientContact
        fields = ('id', 'client', 'name', 'position', 'phone', 'email', 'is_primary')
        read_only_fields = ('id',)


class ClientListSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    assigned_lawyer_name = serializers.SerializerMethodField()

    class Meta:
        model = Client
        fields = (
            'id',
            'client_number',
            'client_type',
            'full_name',
            'phone',
            'email',
            'status',
            'balance',
            'assigned_lawyer',
            'assigned_lawyer_name',
            'created_at',
        )
        read_only_fields = fields

    def get_assigned_lawyer_name(self, obj):
        if not obj.assigned_lawyer_id:
            return None
        u = obj.assigned_lawyer
        name = u.get_full_name()
        return name if name else u.username


class ClientSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    contacts = ClientContactSerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = (
            'id',
            'client_number',
            'client_type',
            'first_name',
            'last_name',
            'national_id',
            'company_name',
            'commercial_register',
            'tax_number',
            'email',
            'phone',
            'phone_secondary',
            'whatsapp',
            'country',
            'governorate',
            'area',
            'address_details',
            'status',
            'balance',
            'credit_limit',
            'notes',
            'tags',
            'assigned_lawyer',
            'created_at',
            'updated_at',
            'created_by',
            'full_name',
            'contacts',
        )
        read_only_fields = (
            'id',
            'client_number',
            'balance',
            'credit_limit',
            'created_at',
            'updated_at',
            'created_by',
            'full_name',
            'contacts',
        )
