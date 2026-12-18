from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, ResourceNotFoundException
from app.models.compte import Compte, StatutCompte, TypeCompte
from app.models.depot import Depot
from app.models.retrait import Retrait
from app.models.transaction import Transaction, TypeTransaction
from app.models.user import StatutUtilisateur
from app.models.virement import Virement
from app.repositories.compte_repository import CompteRepository
from app.repositories.transaction_repository import TransactionRepository
from app.repositories.user_repository import UserRepository
from app.services.transaction_service import TransactionService


class TransactionServiceImpl(TransactionService):
    def __init__(
        self,
        session: Session,
        compte_repository: CompteRepository,
        transaction_repository: TransactionRepository,
        user_repository: UserRepository,
    ):
        self.session = session
        self.compte_repository = compte_repository
        self.transaction_repository = transaction_repository
        self.user_repository = user_repository

    def deposit(self, account_id: int, amount: Decimal, motif: str | None = None) -> Transaction:
        self._validate_amount(amount)
        compte = self._get_active_account(account_id)
        try:
            self.compte_repository.update_balance(compte, compte.solde + amount)
            transaction = Transaction(type=TypeTransaction.DEPOT, montant=amount, motif=motif)
            return self._save(transaction, Depot(idcompte=account_id))
        except Exception:
            self.session.rollback()
            raise

    def withdraw(self, account_id: int, amount: Decimal, motif: str | None = None) -> Transaction:
        self._validate_amount(amount)
        compte = self._get_active_account(account_id)
        self._check_withdrawal_limit(compte, amount)
        if compte.solde < amount:
            raise BusinessRuleException("Insufficient funds")

        try:
            self.compte_repository.update_balance(compte, compte.solde - amount)
            transaction = Transaction(type=TypeTransaction.RETRAIT, montant=amount, motif=motif)
            return self._save(transaction, Retrait(idcompte=account_id))
        except Exception:
            self.session.rollback()
            raise

    def transfer(
        self,
        source_id: int,
        destination_id: int,
        amount: Decimal,
        motif: str | None = None,
    ) -> Transaction:
        self._validate_amount(amount)
        if source_id == destination_id:
            raise BusinessRuleException("Source and destination accounts must be different")

        accounts = {}
        for account_id in sorted((source_id, destination_id)):
            compte = self.compte_repository.get_by_id_for_update(account_id)
            if compte is None:
                raise ResourceNotFoundException("Account not found")
            accounts[account_id] = compte

        source = accounts[source_id]
        destination = accounts[destination_id]
        self._check_active_account(source)
        self._check_active_account(destination)

        if source.iduser != destination.iduser:
            raise BusinessRuleException("Transfers must be between accounts of the same client")
        if source.typecompte == destination.typecompte:
            raise BusinessRuleException("Transfers must be between current and savings accounts")
        if source.solde < amount:
            raise BusinessRuleException("Insufficient funds")

        try:
            self.compte_repository.update_balance(source, source.solde - amount)
            self.compte_repository.update_balance(destination, destination.solde + amount)
            transaction = Transaction(type=TypeTransaction.VIREMENT, montant=amount, motif=motif)
            detail = Virement(idcomptesource=source_id, idcompte_destination=destination_id)
            return self._save(transaction, detail)
        except Exception:
            self.session.rollback()
            raise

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
        return self.transaction_repository.list(
            account_id=account_id,
            type_transaction=type_transaction,
            date_from=date_from,
            date_to=date_to,
            amount_min=amount_min,
            amount_max=amount_max,
            offset=offset,
            limit=limit,
        )

    def _get_active_account(self, account_id: int) -> Compte:
        compte = self.compte_repository.get_by_id_for_update(account_id)
        if compte is None:
            raise ResourceNotFoundException("Account not found")
        self._check_active_account(compte)
        return compte

    def _check_active_account(self, compte: Compte) -> None:
        if compte.statut != StatutCompte.ACTIF:
            raise BusinessRuleException("Blocked accounts cannot be used")

        user = self.user_repository.get_by_id_for_update(compte.iduser)
        if user is None:
            raise ResourceNotFoundException("Account owner not found")
        if user.statut != StatutUtilisateur.ACTIF:
            raise BusinessRuleException("Blocked users cannot make transactions")

    def _check_withdrawal_limit(self, compte: Compte, amount: Decimal) -> None:
        if compte.typecompte == TypeCompte.COURANT:
            per_operation_limit = Decimal("2000.00")
            daily_limit = Decimal("5000.00")
        else:
            per_operation_limit = Decimal("500.00")
            daily_limit = Decimal("1000.00")

        if amount > per_operation_limit:
            raise BusinessRuleException("Withdrawal exceeds the per-operation limit")

        now = datetime.now(ZoneInfo("Africa/Casablanca"))
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        withdrawn = self.transaction_repository.daily_withdrawal_total(compte.id, start, now)
        if withdrawn + amount > daily_limit:
            raise BusinessRuleException("Withdrawal exceeds the daily limit")

    def _validate_amount(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0:
            raise BusinessRuleException("Amount must be greater than zero")

    def _save(self, transaction: Transaction, detail: Depot | Retrait | Virement) -> Transaction:
        try:
            self.transaction_repository.create(transaction)
            if isinstance(detail, Depot):
                detail.idtransaction = transaction.id
                self.transaction_repository.create_depot(detail)
            elif isinstance(detail, Retrait):
                detail.idtransaction = transaction.id
                self.transaction_repository.create_retrait(detail)
            else:
                detail.idtransaction = transaction.id
                self.transaction_repository.create_virement(detail)

            self.session.commit()
            self.session.refresh(transaction)
            return transaction
        except Exception:
            self.session.rollback()
            raise
