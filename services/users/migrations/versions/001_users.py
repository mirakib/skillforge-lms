from alembic import op

revision = "001"
down_revision = None


def upgrade():
    op.execute("""
        CREATE TABLE users (
            id UUID PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('student', 'instructor'))
        )
    """)


def downgrade():
    op.drop_table("users")
