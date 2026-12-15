import pytest

from bank.repository import AccountRepository
from bank.service import AccountService


@pytest.fixture
def repo():
    return AccountRepository()


@pytest.fixture
def service(repo):
    return AccountService(repo)
