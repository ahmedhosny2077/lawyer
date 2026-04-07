import pytest
from apps.accounts.models import User


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self):
        user = User.objects.create_user(
            username='testuser',
            email='test@lexoffice.com',
            password='testpass123',
            first_name='أحمد',
            last_name='محمد',
            role='lawyer',
        )
        assert user.username == 'testuser'
        assert user.role == 'lawyer'
        assert user.check_password('testpass123')
        assert str(user) == 'أحمد محمد - محامي'

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            username='superadmin',
            email='admin@lexoffice.com',
            password='admin123',
        )
        assert user.is_staff is True
        assert user.is_superuser is True

    def test_user_roles(self):
        for role_code, role_name in User.ROLE_CHOICES:
            user = User.objects.create_user(
                username=f'user_{role_code}',
                password='pass123',
                role=role_code,
            )
            assert user.role == role_code
