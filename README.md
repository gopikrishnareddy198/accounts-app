# accounts-app

Core account ledger for the retail banking backend.

## Layout

| Module | Purpose |
| --- | --- |
| `bank/models.py` | Domain models (`Account`, `Transaction`) and enums |
| `bank/money.py` | Money parsing / rounding helpers. **All amounts must go through `to_money`.** |
| `bank/repository.py` | In-memory account store (swap for the DB-backed repo in prod) |
| `bank/service.py` | `AccountService` – open accounts, deposit, withdraw |
| `bank/exceptions.py` | Domain exceptions |

## Conventions

- Money is always `decimal.Decimal`, quantized to 2dp with `ROUND_HALF_UP`. Never use `float`.
- Every balance change must produce a `Transaction` so the ledger can be reconciled
  (`sum(transactions) == balance`).
- Mutations on an account must hold `account.lock`.
- Timestamps are timezone-aware UTC.

## Running tests

```bash
python -m venv .venv
.venv/Scripts/activate      # or source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
```
