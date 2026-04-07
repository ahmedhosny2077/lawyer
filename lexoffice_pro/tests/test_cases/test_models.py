import pytest
from apps.cases.models import Case


@pytest.mark.django_db
class TestCaseModel:
    def test_auto_case_number(self, sample_client, lawyer_user):
        case = Case.objects.create(
            title='قضية تجريبية',
            case_type='civil',
            client=sample_client,
            lead_lawyer=lawyer_user,
            created_by=lawyer_user,
        )
        assert case.case_number.startswith('CASE-')
        assert str(case) == f'{case.case_number} - قضية تجريبية'

    def test_case_status_choices(self, sample_client, lawyer_user):
        case = Case.objects.create(
            title='قضية حالة',
            case_type='criminal',
            status='active',
            client=sample_client,
            lead_lawyer=lawyer_user,
            created_by=lawyer_user,
        )
        assert case.status == 'active'
        case.status = 'closed_won'
        case.save()
        case.refresh_from_db()
        assert case.status == 'closed_won'
