from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("nom", sa.Enum("CLIENT", "GESTIONNAIRE", "ADMIN", name="nomrole"), nullable=False),
        sa.UniqueConstraint("nom"),
    )
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("nom", sa.String(length=100), nullable=False),
        sa.Column("prenom", sa.String(length=100), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("statut", sa.Enum("ACTIF", "BLOQUE", name="statututilisateur"), nullable=False),
        sa.Column("id_role", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["id_role"], ["roles.id"]),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "affectations",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("idclient", sa.Integer(), nullable=False),
        sa.Column("idgestionnaire", sa.Integer(), nullable=False),
        sa.Column("date_affectation", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["idclient"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["idgestionnaire"], ["users.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_affectations_idclient", "affectations", ["idclient"])
    op.create_index("ix_affectations_idgestionnaire", "affectations", ["idgestionnaire"])

    op.create_table(
        "comptes",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("numerocompte", sa.String(length=34), nullable=False),
        sa.Column("solde", sa.Numeric(precision=15, scale=2), server_default=sa.text("0.00"), nullable=False),
        sa.Column("typecompte", sa.Enum("COURANT", "EPARGNE", name="type_compte"), nullable=False),
        sa.Column("statut", sa.Enum("ACTIF", "BLOQUE", name="statut_compte"), server_default=sa.text("'ACTIF'"), nullable=False),
        sa.Column("dateouverture", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("iduser", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["iduser"], ["users.id"], ondelete="RESTRICT"),
        sa.UniqueConstraint("iduser", "typecompte", name="uq_compte_user_type"),
        sa.UniqueConstraint("numerocompte"),
    )
    op.create_index("ix_comptes_iduser", "comptes", ["iduser"])
    op.create_index("ix_comptes_numerocompte", "comptes", ["numerocompte"])

    op.create_table(
        "transactions",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("type", sa.Enum("DEPOT", "RETRAIT", "VIREMENT", name="type_transaction"), nullable=False),
        sa.Column("montant", sa.Numeric(precision=15, scale=2), nullable=False),
        sa.Column("date", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("motif", sa.String(length=500), nullable=True),
    )
    op.create_index("ix_transactions_type", "transactions", ["type"])
    op.create_index("ix_transactions_date", "transactions", ["date"])

    op.create_table(
        "depots",
        sa.Column("idtransaction", sa.Integer(), nullable=False),
        sa.Column("idcompte", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["idcompte"], ["comptes.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["idtransaction"], ["transactions.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("idtransaction"),
    )
    op.create_index("ix_depots_idcompte", "depots", ["idcompte"])

    op.create_table(
        "retraits",
        sa.Column("idtransaction", sa.Integer(), nullable=False),
        sa.Column("idcompte", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["idcompte"], ["comptes.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["idtransaction"], ["transactions.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("idtransaction"),
    )
    op.create_index("ix_retraits_idcompte", "retraits", ["idcompte"])

    op.create_table(
        "virements",
        sa.Column("idtransaction", sa.Integer(), nullable=False),
        sa.Column("idcomptesource", sa.Integer(), nullable=False),
        sa.Column("idcompte_destination", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["idcompte_destination"], ["comptes.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["idcomptesource"], ["comptes.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["idtransaction"], ["transactions.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("idtransaction"),
    )
    op.create_index("ix_virements_idcomptesource", "virements", ["idcomptesource"])
    op.create_index("ix_virements_idcompte_destination", "virements", ["idcompte_destination"])


def downgrade() -> None:
    op.drop_index("ix_virements_idcompte_destination", table_name="virements")
    op.drop_index("ix_virements_idcomptesource", table_name="virements")
    op.drop_table("virements")
    op.drop_index("ix_retraits_idcompte", table_name="retraits")
    op.drop_table("retraits")
    op.drop_index("ix_depots_idcompte", table_name="depots")
    op.drop_table("depots")
    op.drop_index("ix_transactions_date", table_name="transactions")
    op.drop_index("ix_transactions_type", table_name="transactions")
    op.drop_table("transactions")
    op.drop_index("ix_comptes_numerocompte", table_name="comptes")
    op.drop_index("ix_comptes_iduser", table_name="comptes")
    op.drop_table("comptes")
    op.drop_index("ix_affectations_idgestionnaire", table_name="affectations")
    op.drop_index("ix_affectations_idclient", table_name="affectations")
    op.drop_table("affectations")
    op.drop_table("users")
    op.drop_table("roles")

    bind = op.get_bind()
    sa.Enum(name="type_transaction").drop(bind, checkfirst=True)
    sa.Enum(name="statut_compte").drop(bind, checkfirst=True)
    sa.Enum(name="type_compte").drop(bind, checkfirst=True)
    sa.Enum(name="statututilisateur").drop(bind, checkfirst=True)
    sa.Enum(name="nomrole").drop(bind, checkfirst=True)
