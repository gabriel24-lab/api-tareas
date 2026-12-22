"""usuarios y dueño de cada tarea

Revision ID: 97d3c4aa175f
Revises: f882fb5bc8b3
Create Date: 2026-12-22 14:23:39.277186
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "97d3c4aa175f"
down_revision: str | Sequence[str] | None = "f882fb5bc8b3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Crea la tabla usuarios y añade usuario_id a cada tarea."""
    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("fecha_creacion", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_usuarios")),
        sqlite_autoincrement=True,
    )
    with op.batch_alter_table("usuarios", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_usuarios_email"), ["email"], unique=True)

    # Las tareas creadas antes de existir los usuarios no tienen dueño y la
    # nueva columna es obligatoria. Al ser datos de desarrollo, se borran.
    # (Añadido a mano: Alembic no puede adivinar qué hacer con ellas.)
    op.execute("DELETE FROM tareas")

    with op.batch_alter_table("tareas", schema=None) as batch_op:
        batch_op.add_column(sa.Column("usuario_id", sa.Integer(), nullable=False))
        batch_op.create_index(batch_op.f("ix_tareas_usuario_id"), ["usuario_id"], unique=False)
        batch_op.create_foreign_key(
            batch_op.f("fk_tareas_usuario_id_usuarios"),
            "usuarios",
            ["usuario_id"],
            ["id"],
            ondelete="CASCADE",
        )


def downgrade() -> None:
    """Quita usuario_id de las tareas y borra la tabla usuarios."""
    with op.batch_alter_table("tareas", schema=None) as batch_op:
        batch_op.drop_constraint(batch_op.f("fk_tareas_usuario_id_usuarios"), type_="foreignkey")
        batch_op.drop_index(batch_op.f("ix_tareas_usuario_id"))
        batch_op.drop_column("usuario_id")

    with op.batch_alter_table("usuarios", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_usuarios_email"))

    op.drop_table("usuarios")
