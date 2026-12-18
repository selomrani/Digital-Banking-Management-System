from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

from app.models.transaction import Transaction, TypeTransaction


class TransactionService(ABC):
    @abstractmethod
    def deposit(self, account_id: int, amount: Decimal, motif: str | None = None) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def withdraw(self, account_id: int, amount: Decimal, motif: str | None = None) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def transfer(
        self,
        source_id: int,
        destination_id: int,
        amount: Decimal,
        motif: str | None = None,
    ) -> Transaction:
        raise NotImplementedError

    @abstractmethod
    def list(
        self,
        *,
        account_id: int | None = None,
        type_transaction: TypeTransaction | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        amount_min: Decimal | None = None,
        amount_max: Decimal | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Transaction], int]:
        raise NotImplementedError
