from alembic import op

revision = "001"
down_revision = None


def upgrade():
    op.execute("""
        CREATE TABLE enrollments (
            id UUID PRIMARY KEY,
            student_id UUID NOT NULL,
            student_name TEXT NOT NULL,
            course_id UUID NOT NULL,
            course_title TEXT NOT NULL,
            lesson_ids UUID[] NOT NULL CHECK (cardinality(lesson_ids) > 0),
            completed_lesson_ids UUID[] NOT NULL DEFAULT '{}',
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            completed_at TIMESTAMPTZ,
            UNIQUE (student_id, course_id)
        )
    """)
    op.execute("CREATE INDEX roster_by_course ON enrollments (course_id, created_at DESC)")
    op.execute("""
        CREATE TABLE outbox (
            sequence BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            id UUID UNIQUE NOT NULL,
            payload JSONB NOT NULL
        )
    """)


def downgrade():
    op.drop_table("outbox")
    op.drop_table("enrollments")
