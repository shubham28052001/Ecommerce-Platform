"""Add user profile and account fields

Revision ID: a750e10c69e5
Revises: 9f6fe6797dec
Create Date: 2026-12-05 09:15:14.121494

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a750e10c69e5'
down_revision = '9f6fe6797dec'
branch_labels = None
depends_on = None



def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('phone_number', sa.String(length=15), nullable=True)
        )

        batch_op.add_column(
            sa.Column('profile_image', sa.String(length=255), nullable=True)
        )

        batch_op.add_column(
            sa.Column(
                'is_verified',
                sa.Boolean(),
                nullable=False,
                server_default=sa.false()
            )
        )

        batch_op.add_column(
            sa.Column(
                'updated_at',
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now()
            )
        )

        batch_op.add_column(
            sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True)
        )

        batch_op.create_unique_constraint(
            'uq_users_phone_number',
            ['phone_number']
        )

    # Remove database-level defaults after existing rows are populated.
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column(
            'is_verified',
            server_default=None
        )

        batch_op.alter_column(
            'updated_at',
            server_default=None
        )


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_constraint(
            'uq_users_phone_number',
            type_='unique'
        )

        batch_op.drop_column('last_login_at')
        batch_op.drop_column('updated_at')
        batch_op.drop_column('is_verified')
        batch_op.drop_column('profile_image')
        batch_op.drop_column('phone_number')

