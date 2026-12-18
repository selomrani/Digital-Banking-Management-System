from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, ConflictException, ResourceNotFoundException
from app.models.affectation import Affectation
from app.models.role import NomRole
from app.models.user import StatutUtilisateur
from app.repositories.affectation_repository import AffectationRepository
from app.repositories.user_repository import UserRepository
from app.services.affectation_service import AffectationService


class AffectationServiceImpl(AffectationService):
    def __init__(
        self,
        session: Session,
        affectation_repository: AffectationRepository,
        user_repository: UserRepository,
    ):
        self.session = session
        self.affectation_repository = affectation_repository
        self.user_repository = user_repository

    def list(
        self,
        *,
        client_id: int | None = None,
        manager_id: int | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Affectation], int]:
        return self.affectation_repository.list(
            client_id=client_id,
            manager_id=manager_id,
            offset=offset,
            limit=limit,
        )

    def assign(self, client_id: int, manager_id: int) -> Affectation:
        client = self.user_repository.get_by_id(client_id)
        manager = self.user_repository.get_by_id(manager_id)
        if client is None or manager is None:
            raise ResourceNotFoundException("Client or manager not found")
        if client.role is None or client.role.nom != NomRole.CLIENT:
            raise BusinessRuleException("The assigned user must be a client")
        if manager.role is None or manager.role.nom != NomRole.GESTIONNAIRE:
            raise BusinessRuleException("The assigned user must be a manager")
        if client.statut != StatutUtilisateur.ACTIF:
            raise BusinessRuleException("Blocked clients cannot be assigned")
        if manager.statut != StatutUtilisateur.ACTIF:
            raise BusinessRuleException("The manager is blocked")

        current = self.affectation_repository.get_latest_for_client(client_id)
        if current is not None and current.idgestionnaire == manager_id:
            raise ConflictException("The client is already assigned to this manager")

        affectation = Affectation(idclient=client_id, idgestionnaire=manager_id)
        try:
            self.affectation_repository.create(affectation)
            self.session.commit()
            self.session.refresh(affectation)
            return affectation
        except Exception:
            self.session.rollback()
            raise
