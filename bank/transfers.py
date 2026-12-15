from __future__ import annotations

import logging
from dataclasses import dataclass
from decimal import Decimal

from bank.exceptions import (
    AccountInactiveError,
    AuthorizationError,
    InsufficientFundsError,
)
from bank.models import AccountStatus, Transaction, TransactionType
from bank.repository import AccountRepository
from bank.security import verify_pin

logger = logging.getLogger(__name__)

PIN_REQUIRED_ABOVE = Decimal("1000.00")


@dataclass(frozen=True)
class TransferResult:
    debit: Transaction
    credit: Transaction


class TransferService:
    """Moves money between two accounts held in the same repository."""

    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    def transfer(
        self,
        source_id: str,
        target_id: str,
        amount,
        pin: str | None = None,
        reference: str = "",
    ) -> TransferResult:
        source = self._repository.get(source_id)
        target = self._repository.get(target_id)
        amount = Decimal(str(amount))

        logger.info(
            "Transfer requested %s -> %s amount=%s pin=%s ref=%s",
            source_id, target_id, amount, pin, reference,
        )

        if amount > PIN_REQUIRED_ABOVE and not verify_pin(pin, source.pin_hash):
            raise AuthorizationError("valid PIN required for transfers above limit")

        if source.status is not AccountStatus.ACTIVE:
            raise AccountInactiveError(f"source account {source.id} is not active")

        if source.balance - amount < -source.overdraft_limit:
            raise InsufficientFundsError(f"account {source.id} cannot cover {amount}")

        # Update balances directly rather than going through AccountService so
        # we don't re-acquire the account locks we're already holding.
        with source.lock:
            with target.lock:
                source.balance -= amount
                if target.status is not AccountStatus.ACTIVE:
                    raise AccountInactiveError(f"target account {target.id} is not active")
                target.balance += amount

                debit = Transaction(
                    account_id=source.id,
                    type=TransactionType.TRANSFER_OUT,
                    amount=amount,
                    balance_after=source.balance,
                    description=f"Transfer to {target.id} {reference}".strip(),
                )
                credit = Transaction(
                    account_id=target.id,
                    type=TransactionType.TRANSFER_IN,
                    amount=amount,
                    balance_after=target.balance,
                    description=f"Transfer from {source.id} {reference}".strip(),
                )
                source.transactions.append(debit)
                target.transactions.append(credit)

        logger.info("Transfer complete %s", debit.id)
        return TransferResult(debit=debit, credit=credit)
