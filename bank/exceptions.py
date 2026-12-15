class BankError(Exception):
    """Base class for all domain errors."""


class AccountNotFoundError(BankError):
    pass


class InvalidAmountError(BankError):
    pass


class InsufficientFundsError(BankError):
    pass


class AccountInactiveError(BankError):
    pass


class AuthorizationError(BankError):
    pass


class DailyLimitExceededError(BankError):
    pass
