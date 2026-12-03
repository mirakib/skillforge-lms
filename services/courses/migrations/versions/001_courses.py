from alembic import op

revision = "001"
down_revision = None


def upgrade():
    op.execute("""
        CREATE TABLE courses (
            id UUID PRIMARY KEY,
            instructor_id UUID NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            level TEXT NOT NULL,
            published BOOLEAN NOT NULL DEFAULT false,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX courses_by_instructor ON courses (instructor_id, created_at DESC)")
    op.execute("""
        CREATE TABLE lessons (
            id UUID PRIMARY KEY,
            course_id UUID NOT NULL REFERENCES courses (id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            video_url TEXT,
            position INTEGER NOT NULL,
            UNIQUE (course_id, position)
        )
    """)


def downgrade():
    op.drop_table("lessons")
    op.drop_table("courses")
