from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.depot import Depot
from app.models.retrait import Retrait
from app.models.transaction import Transaction, TypeTransaction
from app.models.virement import Virement


class TransactionRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, transaction_id: int) -> Transaction | None:
        return self.session.get(Transaction, transaction_id)

    def daily_withdrawal_total(self, account_id: int, start: datetime, end: datetime) -> Decimal:
        statement = (
            select(func.coalesce(func.sum(Transaction.montant), 0))
            .join(Retrait, Retrait.idtransaction == Transaction.id)
            .where(
                Retrait.idcompte == account_id,
                Transaction.date >= start,
                Transaction.date <= end,
            )
        )
        return self.session.scalar(statement) or Decimal("0.00")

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
        filters = []
        if account_id is not None:
            filters.append(
                or_(
                    select(Depot.idtransaction)
                    .where(Depot.idtransaction == Transaction.id, Depot.idcompte == account_id)
                    .exists(),
                    select(Retrait.idtransaction)
                    .where(Retrait.idtransaction == Transaction.id, Retrait.idcompte == account_id)
                    .exists(),
                    select(Virement.idtransaction)
                    .where(
                        Virement.idtransaction == Transaction.id,
                        or_(
                            Virement.idcomptesource == account_id,
                            Virement.idcompte_destination == account_id,
                        ),
                    )
                    .exists(),
                )
            )
        if type_transaction is not None:
            filters.append(Transaction.type == type_transaction)
        if date_from is not None:
            filters.append(Transaction.date >= date_from)
        if date_to is not None:
            filters.append(Transaction.date <= date_to)
        if amount_min is not None:
            filters.append(Transaction.montant >= amount_min)
        if amount_max is not None:
            filters.append(Transaction.montant <= amount_max)

        statement = (
            select(Transaction)
            .where(*filters)
            .order_by(Transaction.date.desc(), Transaction.id.desc())
            .offset(offset)
            .limit(limit)
        )
        count_statement = select(func.count()).select_from(Transaction).where(*filters)
        transactions = list(self.session.scalars(statement).all())
        total = self.session.scalar(count_statement) or 0
        return transactions, total

    def create(self, transaction: Transaction) -> Transaction:
        self.session.add(transaction)
        self.session.flush()
        return transaction

    def create_depot(self, depot: Depot) -> Depot:
        self.session.add(depot)
        self.session.flush()
        return depot

    def create_retrait(self, retrait: Retrait) -> Retrait:
        self.session.add(retrait)
        self.session.flush()
        return retrait

    def create_virement(self, virement: Virement) -> Virement:
        self.session.add(virement)
        self.session.flush()
        return virement
