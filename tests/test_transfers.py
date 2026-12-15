from decimal import Decimal

import pytest

from bank.exceptions import AuthorizationError, InsufficientFundsError
from bank.models import AccountType, TransactionType
from bank.transfers import TransferService


@pytest.fixture
def transfers(repo):
    return TransferService(repo)


def test_transfer_moves_funds(service, transfers):
    a = service.open_account("Alice", AccountType.CHECKING, initial_deposit="500")
    b = service.open_account("Bob", AccountType.CHECKING)

    result = transfers.transfer(a.id, b.id, "200.00", reference="rent")

    assert a.balance == Decimal("300.00")
    assert b.balance == Decimal("200.00")
    assert result.debit.type == TransactionType.TRANSFER_OUT
    assert result.credit.type == TransactionType.TRANSFER_IN


def test_transfer_insufficient_funds(service, transfers):
    a = service.open_account("Alice", AccountType.CHECKING, initial_deposit="50")
    b = service.open_account("Bob", AccountType.CHECKING)

    with pytest.raises(InsufficientFundsError):
        transfers.transfer(a.id, b.id, "100")


def test_large_transfer_requires_pin(service, transfers):
    a = service.open_account("Alice", AccountType.CHECKING, initial_deposit="5000", pin="1234")
    b = service.open_account("Bob", AccountType.CHECKING)

    with pytest.raises(AuthorizationError):
        transfers.transfer(a.id, b.id, "1500", pin="0000")

    transfers.transfer(a.id, b.id, "1500", pin="1234")
    assert b.balance == Decimal("1500")
