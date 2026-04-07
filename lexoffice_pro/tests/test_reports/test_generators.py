import pytest
from datetime import date


@pytest.mark.django_db
class TestReportGenerators:
    def test_financial_report_generator(self):
        from apps.reports.generators.financial import FinancialReportGenerator
        generator = FinancialReportGenerator()
        today = date.today()
        start = today.replace(month=1, day=1)
        result = generator.generate(start_date=start, end_date=today)
        assert isinstance(result, dict)

    def test_cases_report_generator(self):
        from apps.reports.generators.cases import CasesReportGenerator
        generator = CasesReportGenerator()
        today = date.today()
        start = today.replace(month=1, day=1)
        result = generator.generate(start_date=start, end_date=today)
        assert isinstance(result, dict)
