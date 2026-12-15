from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from bank.exceptions import InvalidAmountError

CENT = Decimal("0.01")


def quantize(value: Decimal) -> Decimal:
    """Round a Decimal to 2dp using bank rounding rules (half-up)."""
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def to_money(value) -> Decimal:
    """Parse a user-supplied amount into a positive, 2dp Decimal.

    Accepts str, int or Decimal. Floats are rejected because they cannot
    represent most decimal fractions exactly.
    """
    if isinstance(value, float):
        raise InvalidAmountError("float amounts are not allowed; pass a str or Decimal")
    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise InvalidAmountError(f"invalid amount: {value!r}") from exc
    if not amount.is_finite() or amount <= 0:
        raise InvalidAmountError(f"amount must be positive: {value!r}")
    return quantize(amount)
