import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import UUID, uuid4

from fastapi import Header, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from common.platform import create_app, engine, role
from outbox import start_worker

course_url = os.getenv("COURSE_URL", "http://courses:8000")
user_url = os.getenv("USER_URL", "http://users:8000")
student = role("student")
instructor = role("instructor")


class EnrollmentForm(BaseModel):
    course_id: UUID


def lookup(url, authorization=None):
    request = Request(url, headers={"Authorization": authorization} if authorization else {})
    try:
        with urlopen(request, timeout=2) as response:
            return json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            raise HTTPException(404, "Required record not found.") from exc
    except (URLError, TimeoutError):
        pass
    raise HTTPException(503, "A required service is temporarily unavailable.")


def ready():
    lookup(f"{course_url}/health/ready")
    lookup(f"{user_url}/health/ready")


app = create_app(start_worker=start_worker, ready_dependency=ready)


def enrollment_view(row):
    result = dict(row)
    complete = len(result["completed_lesson_ids"])
    result["progress"] = (100 * complete) // len(result["lesson_ids"])
    return result


def owned_enrollment(connection, enrollment_id, student_id, lock=False):
    lock_clause = " FOR UPDATE" if lock else ""
    row = connection.execute(text(f"""
        SELECT * FROM enrollments WHERE id = :id AND student_id = :student{lock_clause}
    """), {"id": enrollment_id, "student": student_id}).mappings().first()
    if row is None:
        raise HTTPException(404, "Enrollment not found.")
    return row


def record_event(connection, kind, enrollment):
    payload = {"id": str(uuid4()), "kind": kind, "student_id": str(enrollment["student_id"]),
               "course_id": str(enrollment["course_id"]), "course_title": enrollment["course_title"]}
    connection.execute(text("INSERT INTO outbox (id, payload) VALUES (:id, CAST(:payload AS jsonb))"),
                       {"id": UUID(payload["id"]), "payload": json.dumps(payload)})


@app.get("/api/enrollments")
def my_enrollments(user=student):
    with engine.connect() as connection:
        rows = connection.execute(text("""
            SELECT * FROM enrollments WHERE student_id = :student ORDER BY created_at DESC
        """), {"student": user["sub"]}).mappings()
        return [enrollment_view(row) for row in rows]


@app.post("/api/enrollments", status_code=201)
def enroll(data: EnrollmentForm, authorization: str = Header(), user=student):
    with engine.connect() as connection:
        previous = connection.execute(text("""
            SELECT * FROM enrollments WHERE student_id = :student AND course_id = :course
        """), {"student": user["sub"], "course": data.course_id}).mappings().first()
    if previous:
        return enrollment_view(previous)

    course = lookup(f"{course_url}/internal/courses/{data.course_id}")
    profile = lookup(f"{user_url}/api/users/me", authorization)
    params = {
        "id": uuid4(), "student": user["sub"], "name": profile["name"], "course": data.course_id,
        "title": course["title"], "lessons": [UUID(lesson["id"]) for lesson in course["lessons"]],
    }
    with engine.begin() as connection:
        row = connection.execute(text("""
            INSERT INTO enrollments (id, student_id, student_name, course_id, course_title, lesson_ids)
            VALUES (:id, :student, :name, :course, :title, :lessons)
            ON CONFLICT (student_id, course_id) DO NOTHING RETURNING *
        """), params).mappings().first()
        if row:
            record_event(connection, "enrolled", row)
        else:
            row = connection.execute(text("""
                SELECT * FROM enrollments WHERE student_id = :student AND course_id = :course
            """), params).mappings().one()
        return enrollment_view(row)


@app.get("/api/enrollments/{enrollment_id}/learn")
def learn(enrollment_id: UUID, user=student):
    with engine.connect() as connection:
        enrollment = enrollment_view(owned_enrollment(connection, enrollment_id, user["sub"]))
    course = lookup(f"{course_url}/internal/courses/{enrollment['course_id']}")
    return {"enrollment": enrollment, "course": course}


@app.put("/api/enrollments/{enrollment_id}/lessons/{lesson_id}")
def complete_lesson(enrollment_id: UUID, lesson_id: UUID, user=student):
    with engine.begin() as connection:
        row = owned_enrollment(connection, enrollment_id, user["sub"], lock=True)
        if lesson_id not in row["lesson_ids"]:
            raise HTTPException(404, "Lesson is outside this enrollment.")
        if lesson_id in row["completed_lesson_ids"]:
            return enrollment_view(row)
        completed = [*row["completed_lesson_ids"], lesson_id]
        finished = len(completed) == len(row["lesson_ids"])
        updated = connection.execute(text("""
            UPDATE enrollments SET completed_lesson_ids = :completed, updated_at = now(),
                completed_at = CASE WHEN :finished THEN now() ELSE NULL END
            WHERE id = :id RETURNING *
        """), {"completed": completed, "finished": finished, "id": enrollment_id}).mappings().one()
        if finished:
            record_event(connection, "completed", updated)
        return enrollment_view(updated)


@app.get("/api/enrollments/roster/{course_id}")
def roster(course_id: UUID, authorization: str = Header(), _user=instructor):
    lookup(f"{course_url}/api/courses/{course_id}/manage", authorization)
    with engine.connect() as connection:
        rows = connection.execute(text("""
            SELECT * FROM enrollments WHERE course_id = :course ORDER BY created_at DESC
        """), {"course": course_id}).mappings()
        return [
            {key: value for key, value in enrollment_view(row).items()
             if key in {"student_id", "student_name", "created_at", "completed_at", "progress"}}
            for row in rows
        ]
