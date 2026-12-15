from __future__ import annotations

from decimal import Decimal

from bank.exceptions import AccountInactiveError, InsufficientFundsError
from bank.models import Account, AccountType, Transaction, TransactionType
from bank.money import to_money
from bank.repository import AccountRepository


class AccountService:
    def __init__(self, repository: AccountRepository) -> None:
        self._repository = repository

    def open_account(
        self,
        owner: str,
        account_type: AccountType,
        initial_deposit: str | Decimal | None = None,
        overdraft_limit: str | Decimal = "0.00",
    ) -> Account:
        if not owner or not owner.strip():
            raise ValueError("owner is required")
        account = Account(
            owner=owner.strip(),
            account_type=account_type,
            overdraft_limit=Decimal(overdraft_limit),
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

    @staticmethod
    def _ensure_active(account: Account) -> None:
        if not account.is_active:
            raise AccountInactiveError(f"account {account.id} is {account.status.value}")
