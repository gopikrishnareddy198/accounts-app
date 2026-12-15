import csv
import os

from bank.models import AccountType
from bank.statements import HEADER, export_statement


def test_export_statement_writes_csv(service, tmp_path):
    acc = service.open_account("Judy", AccountType.CHECKING, initial_deposit="100")
    service.withdraw(acc.id, "40")

    path = export_statement(acc, str(tmp_path))

    assert os.path.exists(path)
    with open(path) as f:
        rows = [r for r in csv.reader(f) if r]
    assert rows[0] == HEADER
