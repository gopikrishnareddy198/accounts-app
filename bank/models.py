from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_id() -> str:
    return uuid.uuid4().hex


class AccountType(str, Enum):
    CHECKING = "CHECKING"
    SAVINGS = "SAVINGS"


class AccountStatus(str, Enum):
    ACTIVE = "ACTIVE"
    CLOSED = "CLOSED"


class TransactionType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"


@dataclass(frozen=True)
class Transaction:
    account_id: str
    type: TransactionType
    amount: Decimal
    balance_after: Decimal
    description: str = ""
    timestamp: datetime = field(default_factory=utcnow)
    id: str = field(default_factory=_new_id)


@dataclass
class Account:
    owner: str
    account_type: AccountType
    balance: Decimal = Decimal("0.00")
    overdraft_limit: Decimal = Decimal("0.00")
    status: AccountStatus = AccountStatus.ACTIVE
    id: str = field(default_factory=_new_id)
    created_at: datetime = field(default_factory=utcnow)
    transactions: list[Transaction] = field(default_factory=list, repr=False)
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False, compare=False)

    @property
    def is_active(self) -> bool:
        return self.status is AccountStatus.ACTIVE
