from decimal import Decimal

from bank.interest import InterestCalculator
from bank.models import AccountType


def test_daily_interest_is_positive():
    calc = InterestCalculator()
    assert calc.daily_interest(Decimal("1000.00"), AccountType.SAVINGS) > 0


def test_monthly_accrual_increases_balance(service):
    acc = service.open_account("Grace", AccountType.SAVINGS, initial_deposit="10000")
    earned = InterestCalculator().accrue_monthly(acc)
    assert earned > 0
    assert acc.balance > Decimal("10000")


def test_run_monthly_accrual_reports_no_failures(service, repo):
    service.open_account("Heidi", AccountType.SAVINGS, initial_deposit="100")
    service.open_account("Ivan", AccountType.CHECKING, initial_deposit="100")
    assert InterestCalculator().run_monthly_accrual(repo.list_all()) == []
