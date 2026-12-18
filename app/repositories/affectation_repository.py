from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.affectation import Affectation


class AffectationRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, affectation_id: int) -> Affectation | None:
        return self.session.get(Affectation, affectation_id)

    def get_latest_for_client(self, client_id: int) -> Affectation | None:
        statement = (
            select(Affectation)
            .where(Affectation.idclient == client_id)
            .order_by(Affectation.date_affectation.desc(), Affectation.id.desc())
            .limit(1)
        )
        return self.session.scalar(statement)

    def list(
        self,
        *,
        client_id: int | None = None,
        manager_id: int | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[Affectation], int]:
        filters = []
        if client_id is not None:
            filters.append(Affectation.idclient == client_id)
        if manager_id is not None:
            filters.append(Affectation.idgestionnaire == manager_id)

        statement = (
            select(Affectation)
            .where(*filters)
            .order_by(Affectation.date_affectation.desc(), Affectation.id.desc())
            .offset(offset)
            .limit(limit)
        )
        count_statement = select(func.count()).select_from(Affectation).where(*filters)
        affectations = list(self.session.scalars(statement).all())
        total = self.session.scalar(count_statement) or 0
        return affectations, total

    def create(self, affectation: Affectation) -> Affectation:
        self.session.add(affectation)
        self.session.flush()
        return affectation
