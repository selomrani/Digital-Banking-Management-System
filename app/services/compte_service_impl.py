from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, ConflictException, ResourceNotFoundException
from app.models.compte import Compte, StatutCompte, TypeCompte
from app.models.role import NomRole
from app.models.user import StatutUtilisateur
from app.repositories.compte_repository import CompteRepository
from app.repositories.user_repository import UserRepository
from app.services.compte_service import CompteService


class CompteServiceImpl(CompteService):
    def __init__(
        self,
        session: Session,
        compte_repository: CompteRepository,
        user_repository: UserRepository,
    ):
        self.session = session
        self.compte_repository = compte_repository
        self.user_repository = user_repository

    def get_by_id(self, compte_id: int) -> Compte:
        compte = self.compte_repository.get_by_id(compte_id)
        if compte is None:
            raise ResourceNotFoundException("Account not found")
        return compte

    def list(
        self,
        *,
        user_id: int | None = None,
        type_compte: TypeCompte | None = None,
        statut: StatutCompte | None = None,
        search: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Compte], int]:
        return self.compte_repository.list(
            user_id=user_id,
            type_compte=type_compte,
            statut=statut,
            search=search,
            offset=offset,
            limit=limit,
        )

    def create(self, user_id: int, type_compte: TypeCompte) -> Compte:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise ResourceNotFoundException("User not found")
        if user.role is None or user.role.nom != NomRole.CLIENT:
            raise BusinessRuleException("Only clients can have accounts")
        if user.statut != StatutUtilisateur.ACTIF:
            raise BusinessRuleException("Blocked users cannot open accounts")

        comptes, _ = self.compte_repository.list(user_id=user_id, type_compte=type_compte, limit=1)
        if comptes:
            raise ConflictException("The client already has an account of this type")

        compte = Compte(
            numerocompte=uuid4().hex.upper(),
            typecompte=type_compte,
            iduser=user_id,
        )
        try:
            self.compte_repository.create(compte)
            self.session.commit()
            self.session.refresh(compte)
            return compte
        except Exception:
            self.session.rollback()
            raise

    def update_status(self, compte_id: int, statut: StatutCompte) -> Compte:
        compte = self.get_by_id(compte_id)
        try:
            self.compte_repository.update_status(compte, statut)
            self.session.commit()
            self.session.refresh(compte)
            return compte
        except Exception:
            self.session.rollback()
            raise
