from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.user import StatutUtilisateur, User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_id_for_update(self, user_id: int) -> User | None:
        statement = select(User).where(User.id == user_id).with_for_update()
        return self.session.scalar(statement)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.session.scalar(statement)

    def list(
        self,
        *,
        search: str | None = None,
        status: StatutUtilisateur | None = None,
        role_id: int | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> tuple[list[User], int]:
        filters = []
        if search:
            term = f"%{search.strip()}%"
            filters.append(or_(User.nom.ilike(term), User.prenom.ilike(term), User.email.ilike(term)))
        if status is not None:
            filters.append(User.statut == status)
        if role_id is not None:
            filters.append(User.id_role == role_id)

        statement = select(User).where(*filters).order_by(User.id).offset(offset).limit(limit)
        count_statement = select(func.count()).select_from(User).where(*filters)
        users = list(self.session.scalars(statement).all())
        total = self.session.scalar(count_statement) or 0
        return users, total

    def create(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        return user

    def update(self, user: User, values: dict[str, object]) -> User:
        allowed_fields = {"nom", "prenom", "email", "statut"}
        for field, value in values.items():
            if field in allowed_fields and value is not None:
                setattr(user, field, value)
        self.session.flush()
        return user
