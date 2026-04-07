import pytest
from apps.clients.models import Client


@pytest.mark.django_db
class TestClientModel:
    def test_auto_client_number(self, admin_user):
        client = Client.objects.create(
            first_name='محمد',
            last_name='أحمد',
            phone='+96512345678',
            created_by=admin_user,
        )
        assert client.client_number.startswith('CL')
        assert len(client.client_number) == 7

    def test_individual_str(self, admin_user):
        client = Client.objects.create(
            first_name='سارة',
            last_name='العلي',
            client_type='individual',
            phone='+96511111111',
            created_by=admin_user,
        )
        assert str(client) == 'سارة العلي'

    def test_company_str(self, admin_user):
        client = Client.objects.create(
            first_name='ممثل',
            last_name='الشركة',
            client_type='company',
            company_name='شركة الخليج للمحاماة',
            phone='+96522222222',
            created_by=admin_user,
        )
        assert str(client) == 'شركة الخليج للمحاماة'

    def test_full_name_property(self, admin_user):
        client = Client.objects.create(
            first_name='خالد',
            last_name='المطيري',
            phone='+96533333333',
            created_by=admin_user,
        )
        assert client.full_name == 'خالد المطيري'
