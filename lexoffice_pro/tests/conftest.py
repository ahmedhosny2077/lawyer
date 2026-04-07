import pytest
from django.test import Client


@pytest.fixture
def api_client():
    return Client()


@pytest.fixture
def admin_user(db):
    from apps.accounts.models import User
    return User.objects.create_superuser(
        username='admin',
        email='admin@lexoffice.com',
        password='admin123456',
        first_name='مدير',
        last_name='النظام',
        role='admin',
    )


@pytest.fixture
def lawyer_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(
        username='lawyer1',
        email='lawyer@lexoffice.com',
        password='lawyer123456',
        first_name='أحمد',
        last_name='المحامي',
        role='lawyer',
    )


@pytest.fixture
def authenticated_client(api_client, admin_user):
    api_client.login(username='admin', password='admin123456')
    return api_client


@pytest.fixture
def sample_client(db, admin_user):
    from apps.clients.models import Client as ClientModel
    return ClientModel.objects.create(
        first_name='محمد',
        last_name='العلي',
        client_type='individual',
        phone='+96512345678',
        email='mohammed@example.com',
        status='active',
        created_by=admin_user,
    )


@pytest.fixture
def sample_case(db, sample_client, lawyer_user):
    from apps.cases.models import Case
    return Case.objects.create(
        title='قضية مدنية تجريبية',
        case_type='civil',
        client=sample_client,
        lead_lawyer=lawyer_user,
        status='active',
        priority='medium',
        created_by=lawyer_user,
    )
