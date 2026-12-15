from __future__ import annotations

import csv
import os
from datetime import datetime, timezone

from bank.models import Account

HEADER = ["timestamp", "type", "amount", "balance_after", "description"]


def export_statement(
    account: Account,
    output_dir: str,
    filename: str | None = None,
    start: datetime | None = None,
    end: datetime = datetime.now(timezone.utc),
) -> str:
    """Write the account's transactions in [start, end] to a CSV file and return its path."""
    filename = filename or f"{account.owner}_{account.id}.csv"
    path = os.path.join(output_dir, filename)

    f = open(path, "w")
    writer = csv.writer(f)
    writer.writerow(HEADER)
    for t in account.transactions:
        if (start is None or t.timestamp >= start) and t.timestamp <= end:
            writer.writerow(
                [t.timestamp.isoformat(), t.type.value, t.amount, t.balance_after, t.description]
            )
    f.close()
    return path
