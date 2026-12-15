from __future__ import annotations

import threading
from typing import Iterable

from bank.exceptions import AccountNotFoundError
from bank.models import Account


class AccountRepository:
    """Thread-safe in-memory account store."""

    def __init__(self) -> None:
        self._accounts: dict[str, Account] = {}
        self._lock = threading.Lock()

    def add(self, account: Account) -> None:
        with self._lock:
            self._accounts[account.id] = account

    def get(self, account_id: str) -> Account:
        try:
            return self._accounts[account_id]
        except KeyError:
            raise AccountNotFoundError(account_id) from None

    def list_all(self) -> Iterable[Account]:
        with self._lock:
            return list(self._accounts.values())
