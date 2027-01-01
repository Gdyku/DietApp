"""seed meal types

Revision ID: 251a0700b406
Revises: 29cd09fdbbc3
Create Date: 2026-12-27 21:39:51.589987

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "251a0700b406"
down_revision: str | Sequence[str] | None = "29cd09fdbbc3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    meal_types = sa.table(
        "meal_types",
        sa.column("code", sa.String),
        sa.column("sort_order", sa.Integer),
    )
    op.bulk_insert(
        meal_types,
        [
            {"code": "breakfast", "sort_order": 1},
            {"code": "second_breakfast", "sort_order": 2},
            {"code": "lunch", "sort_order": 3},
            {"code": "snack", "sort_order": 4},
            {"code": "dinner", "sort_order": 5},
        ],
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM meal_types WHERE code IN "
        "('breakfast', 'second_breakfast', 'lunch', 'snack', 'dinner')"
    )
