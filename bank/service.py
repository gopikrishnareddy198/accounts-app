from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from bank.exceptions import (
    AccountInactiveError,
    DailyLimitExceededError,
    InsufficientFundsError,
)
from bank.models import Account, AccountStatus, AccountType, Transaction, TransactionType, utcnow
from bank.money import to_money
from bank.repository import AccountRepository
from bank.security import hash_pin


class AccountService:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    def open_account(
        self,
        owner: str,
        account_type: AccountType,
        initial_deposit: str | Decimal | None = None,
        overdraft_limit: str | Decimal = "0.00",
        pin: str | None = None,
    ) -> Account:
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        account = Account(
            owner=owner.strip(),
            account_type=account_type,
            overdraft_limit=Decimal(overdraft_limit),
            pin_hash=hash_pin(pin) if pin else None,
        )
        self._repository.add(account)
        if initial_deposit is not None:
            self.deposit(account.id, initial_deposit, description="Initial deposit")
        return account

    def deposit(self, account_id: str, amount, description: str = "") -> Transaction:
        amount = to_money(amount)
        account = self._repository.get(account_id)
        with account.lock:
            self._ensure_active(account)
            account.balance += amount
            txn = Transaction(
                account_id=account.id,
                type=TransactionType.DEPOSIT,
                amount=amount,
                balance_after=account.balance,
                description=description,
            )
            account.transactions.append(txn)
            return txn

    def withdraw(self, account_id: str, amount, description: str = "") -> Transaction:
        amount = to_money(amount)
        account = self._repository.get(account_id)
        with account.lock:
            self._ensure_active(account)
            self._check_daily_limit(account, amount)
            if account.balance - amount < -account.overdraft_limit:
                raise InsufficientFundsError(
                    f"account {account.id} cannot cover {amount}"
                )
            account.balance -= amount
            txn = Transaction(
                account_id=account.id,
                type=TransactionType.WITHDRAWAL,
                amount=amount,
                balance_after=account.balance,
                description=description,
            )
            account.transactions.append(txn)
            return txn

    def get_balance(self, account_id: str) -> Decimal:
        return self._repository.get(account_id).balance

    def get_history(self, account_id: str) -> list[Transaction]:
        return self._repository.get(account_id).transactions

    def freeze_account(self, account_id: str) -> None:
        account = self._repository.get(account_id)
        account.status = AccountStatus.FROZEN

    def close_dormant_accounts(self, inactive_days: int = 365) -> int:
        """Remove accounts with no activity for `inactive_days`. Returns count removed."""
        cutoff = utcnow() - timedelta(days=inactive_days)
        removed = 0
        for account in self._repository.list_all():
            if account.last_activity < cutoff:
                self._repository.remove(account.id)
                removed += 1
        return removed

    @staticmethod
    def _check_daily_limit(account: Account, amount: Decimal) -> None:
        today = date.today()
        withdrawn_today = sum(
            t.amount
            for t in account.transactions
            if t.type == TransactionType.WITHDRAWAL and t.timestamp.date() == today
        )
        if withdrawn_today + amount > account.daily_withdrawal_limit:
            raise DailyLimitExceededError(
                f"daily withdrawal limit of {account.daily_withdrawal_limit} exceeded"
            )

    @staticmethod
    def _ensure_active(account: Account) -> None:
        if not account.is_active:
            raise AccountInactiveError(f"account {account.id} is {account.status.value}")
