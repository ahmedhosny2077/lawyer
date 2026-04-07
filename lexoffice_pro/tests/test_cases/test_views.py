import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestCaseViews:
    def test_case_list_requires_login(self, api_client):
        response = api_client.get(reverse('cases:list'))
        assert response.status_code == 302

    def test_case_list_authenticated(self, authenticated_client):
        response = authenticated_client.get(reverse('cases:list'))
        assert response.status_code == 200

    def test_case_detail(self, authenticated_client, sample_case):
        response = authenticated_client.get(
            reverse('cases:detail', kwargs={'pk': sample_case.pk})
        )
        assert response.status_code == 200
