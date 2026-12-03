import os
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import HTTPException
from pydantic import AnyHttpUrl, BaseModel, StringConstraints
from sqlalchemy import text

from common.demo import INSTRUCTOR_ID
from common.platform import create_app, engine, role

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=120)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=12, max_length=3000)]
Body = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20000)]
Category = Literal["Technology", "Design", "Business", "Data"]
Level = Literal["Beginner", "Intermediate", "Advanced"]


class CourseForm(BaseModel):
    title: Title
    description: Description
    category: Category
    level: Level


class LessonForm(BaseModel):
    title: Title
    content: Body
    video_url: AnyHttpUrl | None = None


instructor = role("instructor")
columns = """c.*, (SELECT count(*) FROM lessons l WHERE l.course_id = c.id) AS lesson_count"""


def find_course(connection, course_id, *, owner=None, published=False, lock=False):
    filters = ["c.id = :id"]
    if owner:
        filters.append("c.instructor_id = :owner")
    if published:
        filters.append("c.published")
    where = " AND ".join(filters)
    lock_clause = " FOR UPDATE" if lock else ""
    row = connection.execute(
        text(f"SELECT {columns} FROM courses c WHERE {where}{lock_clause}"),
        {"id": course_id, "owner": owner},
    ).mappings().first()
    if row is None:
        raise HTTPException(404, "Course not found.")
    return dict(row)


def detail(connection, course, include_content):
    fields = "id, title, position, content, video_url" if include_content else "id, title, position"
    lessons = connection.execute(
        text(f"SELECT {fields} FROM lessons WHERE course_id = :id ORDER BY position"),
        {"id": course["id"]},
    ).mappings()
    return {**course, "lessons": [dict(lesson) for lesson in lessons]}


def seed():
    if not os.getenv("DEMO_PASSWORD"):
        return
    from demo_courses import DEMO_COURSES

    with engine.begin() as connection:
        for course in DEMO_COURSES:
            inserted = connection.execute(text("""
                INSERT INTO courses (id, instructor_id, title, description, category, level, published)
                VALUES (:id, :owner, :title, :description, :category, :level, true)
                ON CONFLICT (id) DO NOTHING RETURNING id
            """), {**course, "owner": INSTRUCTOR_ID}).scalar()
            if inserted:
                for position, (title, content) in enumerate(course["lessons"], start=1):
                    connection.execute(text("""
                        INSERT INTO lessons (id, course_id, title, content, position)
                        VALUES (:id, :course, :title, :content, :position)
                    """), {"id": uuid4(), "course": inserted, "title": title,
                           "content": content, "position": position})


app = create_app(seed=seed)


@app.get("/api/courses/catalog")
def catalog():
    with engine.connect() as connection:
        rows = connection.execute(text(f"SELECT {columns} FROM courses c WHERE c.published ORDER BY c.created_at DESC, c.title"))
        return [dict(row) for row in rows.mappings()]


@app.get("/api/courses/mine")
def owned_courses(user=instructor):
    with engine.connect() as connection:
        rows = connection.execute(
            text(f"SELECT {columns} FROM courses c WHERE c.instructor_id = :owner ORDER BY c.created_at DESC, c.title"),
            {"owner": user["sub"]},
        )
        return [dict(row) for row in rows.mappings()]


@app.get("/api/courses/{course_id}")
def public_course(course_id: UUID):
    with engine.connect() as connection:
        return detail(connection, find_course(connection, course_id, published=True), False)


@app.get("/internal/courses/{course_id}")
def enrollment_course(course_id: UUID):
    with engine.connect() as connection:
        return detail(connection, find_course(connection, course_id, published=True), True)


@app.get("/api/courses/{course_id}/manage")
def manage(course_id: UUID, user=instructor):
    with engine.connect() as connection:
        return detail(connection, find_course(connection, course_id, owner=user["sub"]), True)


@app.post("/api/courses", status_code=201)
def create_course(data: CourseForm, user=instructor):
    course_id = uuid4()
    with engine.begin() as connection:
        connection.execute(text("""
            INSERT INTO courses (id, instructor_id, title, description, category, level)
            VALUES (:id, :owner, :title, :description, :category, :level)
        """), {**data.model_dump(), "id": course_id, "owner": user["sub"]})
        return detail(connection, find_course(connection, course_id), True)


@app.put("/api/courses/{course_id}")
def update_course(course_id: UUID, data: CourseForm, user=instructor):
    with engine.begin() as connection:
        find_course(connection, course_id, owner=user["sub"], lock=True)
        connection.execute(text("""
            UPDATE courses SET title = :title, description = :description, category = :category, level = :level
            WHERE id = :id
        """), {**data.model_dump(), "id": course_id})
        return detail(connection, find_course(connection, course_id), True)


@app.post("/api/courses/{course_id}/publish")
def publish(course_id: UUID, user=instructor):
    with engine.begin() as connection:
        course = find_course(connection, course_id, owner=user["sub"], lock=True)
        if course["lesson_count"] == 0:
            raise HTTPException(409, "Add a lesson before publishing.")
        connection.execute(text("UPDATE courses SET published = true WHERE id = :id"), {"id": course_id})
        return detail(connection, find_course(connection, course_id), True)


@app.post("/api/courses/{course_id}/lessons", status_code=201)
def add_lesson(course_id: UUID, data: LessonForm, user=instructor):
    with engine.begin() as connection:
        course = find_course(connection, course_id, owner=user["sub"], lock=True)
        if course["published"]:
            raise HTTPException(409, "The published syllabus is fixed.")
        position = connection.execute(
            text("SELECT COALESCE(max(position), 0) + 1 FROM lessons WHERE course_id = :id"),
            {"id": course_id},
        ).scalar_one()
        connection.execute(text("""
            INSERT INTO lessons (id, course_id, title, content, video_url, position)
            VALUES (:id, :course, :title, :content, :video_url, :position)
        """), {**data.model_dump(mode="json"), "id": uuid4(), "course": course_id, "position": position})
        return detail(connection, find_course(connection, course_id), True)


@app.put("/api/courses/{course_id}/lessons/{lesson_id}")
def edit_lesson(course_id: UUID, lesson_id: UUID, data: LessonForm, user=instructor):
    with engine.begin() as connection:
        find_course(connection, course_id, owner=user["sub"], lock=True)
        result = connection.execute(text("""
            UPDATE lessons SET title = :title, content = :content, video_url = :video_url
            WHERE course_id = :course AND id = :id
        """), {**data.model_dump(mode="json"), "id": lesson_id, "course": course_id})
        if result.rowcount == 0:
            raise HTTPException(404, "Lesson not found.")
        return detail(connection, find_course(connection, course_id), True)


@app.delete("/api/courses/{course_id}/lessons/{lesson_id}")
def remove_lesson(course_id: UUID, lesson_id: UUID, user=instructor):
    with engine.begin() as connection:
        course = find_course(connection, course_id, owner=user["sub"], lock=True)
        if course["published"]:
            raise HTTPException(409, "The published syllabus is fixed.")
        result = connection.execute(
            text("DELETE FROM lessons WHERE course_id = :course AND id = :id"),
            {"id": lesson_id, "course": course_id},
        )
        if result.rowcount == 0:
            raise HTTPException(404, "Lesson not found.")
        return detail(connection, find_course(connection, course_id), True)
