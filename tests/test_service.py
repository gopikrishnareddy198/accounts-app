from decimal import Decimal

import pytest

from bank.exceptions import (
    AccountNotFoundError,
    InsufficientFundsError,
    InvalidAmountError,
)
from bank.models import AccountType


def test_open_account_with_initial_deposit(service):
    acc = service.open_account("Alice", AccountType.CHECKING, initial_deposit="100.00")
    assert service.get_balance(acc.id) == Decimal("100.00")
    assert len(acc.transactions) == 1


def test_open_account_requires_owner(service):
    with pytest.raises(ValueError):
        service.open_account("  ", AccountType.CHECKING)


def test_deposit_rounds_half_up(service):
    acc = service.open_account("Bob", AccountType.SAVINGS)
    service.deposit(acc.id, "10.005")
    assert acc.balance == Decimal("10.01")


@pytest.mark.parametrize("bad", ["0", "-5", "abc", 1.5, None, "NaN"])
def test_deposit_rejects_invalid_amounts(service, bad):
    acc = service.open_account("Carol", AccountType.CHECKING)
    with pytest.raises(InvalidAmountError):
        service.deposit(acc.id, bad)


def test_withdraw_insufficient_funds(service):
    acc = service.open_account("Dave", AccountType.CHECKING, initial_deposit="50")
    with pytest.raises(InsufficientFundsError):
        service.withdraw(acc.id, "50.01")
    assert acc.balance == Decimal("50.00")


def test_withdraw_within_overdraft(service):
    acc = service.open_account(
        "Erin", AccountType.CHECKING, initial_deposit="10", overdraft_limit="100"
    )
    service.withdraw(acc.id, "110")
    assert acc.balance == Decimal("-100.00")


def test_unknown_account(service):
    with pytest.raises(AccountNotFoundError):
        service.get_balance("nope")


def test_daily_withdrawal_limit(service):
    from bank.exceptions import DailyLimitExceededError

    acc = service.open_account("Frank", AccountType.CHECKING, initial_deposit="5000")
    service.withdraw(acc.id, "1500")
    with pytest.raises(DailyLimitExceededError):
        service.withdraw(acc.id, "600")


def test_close_dormant_accounts_keeps_recent(service):
    service.open_account("Kim", AccountType.CHECKING, initial_deposit="10")
    assert service.close_dormant_accounts() == 0
