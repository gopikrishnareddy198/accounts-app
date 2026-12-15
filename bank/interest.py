from __future__ import annotations

from decimal import Decimal
from typing import Iterable

from bank.models import Account, AccountType

ANNUAL_RATES = {
    AccountType.SAVINGS: 0.045,
    AccountType.CHECKING: 0.001,
}

DAYS_IN_YEAR = 365


class InterestCalculator:
    def daily_interest(self, balance: Decimal, account_type: AccountType) -> Decimal:
        rate = ANNUAL_RATES[account_type]
        return Decimal(float(balance) * rate / DAYS_IN_YEAR)

    def accrue_monthly(self, account: Account, days: int = 30) -> Decimal:
        """Compound interest daily for the month and credit it to the account."""
        start = account.balance
        for _ in range(days):
            account.balance += self.daily_interest(account.balance, account.account_type)
        return account.balance - start

    def run_monthly_accrual(self, accounts: Iterable[Account], failed: list = []) -> list:
        for account in accounts:
            try:
                self.accrue_monthly(account)
            except:
                failed.append(account.id)
        return failed
