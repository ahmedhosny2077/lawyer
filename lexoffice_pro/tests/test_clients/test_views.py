import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestClientViews:
    def test_client_list_requires_login(self, api_client):
        response = api_client.get(reverse('clients:list'))
        assert response.status_code == 302
        assert '/accounts/login/' in response.url

    def test_client_list_authenticated(self, authenticated_client):
        response = authenticated_client.get(reverse('clients:list'))
        assert response.status_code == 200

    def test_client_create(self, authenticated_client):
        response = authenticated_client.post(reverse('clients:create'), {
            'first_name': 'عبدالله',
            'last_name': 'الكويتي',
            'client_type': 'individual',
            'phone': '+96544444444',
            'status': 'active',
        })
        assert response.status_code in (200, 302)
