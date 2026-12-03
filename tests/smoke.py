"""Run the public LearnHub workflow against the local Compose stack."""
import argparse
import json
import os
import subprocess
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

RECOVERY = False


def local_setting(name, default=""):
    if name in os.environ:
        return os.environ[name]
    path = Path(".env")
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == name:
                return value.strip().strip('"').strip("'")
    return default


BASE = os.getenv("LEARNHUB_URL", f"http://localhost:{local_setting('LEARNHUB_PORT', '8080')}")


def call(path, method="GET", token=None, body=None, expect=200):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    request = Request(f"{BASE}{path}", headers=headers, method=method,
                      data=json.dumps(body).encode() if body is not None else None)
    try:
        response = urlopen(request, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        data = response.read()
        if response.status != expect:
            raise AssertionError(f"{method} {path}: expected {expect}, got {response.status}: {data[:400]!r}")
        if not data:
            return None
        if response.headers.get_content_type() == "application/json":
            return json.loads(data)
        return data.decode()


def compose(*args):
    subprocess.run(["docker", "compose", *args], check=True)


def eventual(action, timeout=65):
    deadline = time.monotonic() + timeout
    while True:
        try:
            result = action()
            if result:
                return result
        except (AssertionError, URLError):
            if time.monotonic() >= deadline:
                raise
        if time.monotonic() >= deadline:
            raise AssertionError("Expected state did not arrive before the deadline.")
        time.sleep(1)


class LearnHubSmokeTest(unittest.TestCase):
    def test_instructor_to_student(self):
        self.assertIn("LearnHub", call("/"))
        self.assertEqual(call("/health/live"), {"status": "live"})
        self.assertTrue(call("/api/courses/catalog"))
        call("/internal/courses/00000000-0000-0000-0000-000000000000", expect=404)

        demo_password = local_setting("DEMO_PASSWORD")
        self.assertTrue(demo_password, "Set DEMO_PASSWORD when starting the stack for the smoke test.")
        teacher = call("/api/users/login", "POST", body={
            "email": "instructor@learnhub.example.com", "password": demo_password,
        })["token"]

        suffix = uuid4().hex[:10]
        password = uuid4().hex
        student_data = {"name": f"Student {suffix}", "email": f"student-{suffix}@learnhub.example.com",
                        "password": password, "role": "instructor"}
        registered = call("/api/users/register", "POST", body=student_data, expect=201)
        self.assertEqual(registered["user"]["role"], "student")
        call("/api/users/register", "POST", body=student_data, expect=409)
        student = call("/api/users/login", "POST", body=student_data)["token"]
        profile = call("/api/users/me", "PATCH", student, {"name": f"Learner {suffix}"})

        course_data = {"title": f"Compose smoke test {suffix}", "description": "A course for the local integration test.",
                       "category": "Technology", "level": "Beginner"}
        call("/api/courses", "POST", student, course_data, expect=403)
        course = call("/api/courses", "POST", teacher, course_data, expect=201)
        course_id = course["id"]
        course_path = f"/api/courses/{course_id}"
        call(course_path, expect=404)
        call(f"{course_path}/publish", "POST", teacher, expect=409)

        for name in ("First lesson", "Second lesson"):
            course = call(f"{course_path}/lessons", "POST", teacher,
                          {"title": name, "content": f"Content for {name}.",
                           "video_url": "https://example.com/watch"}, expect=201)
        course = call(f"{course_path}/publish", "POST", teacher)
        self.assertTrue(course["published"])
        self.assertNotIn("content", call(course_path)["lessons"][0])

        another = call("/api/users/register", "POST", body={
            "name": "Another student", "email": f"another-{suffix}@learnhub.example.com", "password": password,
        }, expect=201)["token"]

        if RECOVERY:
            compose("stop", "notifications", "rabbitmq")
        try:
            data = {"course_id": course_id}
            enrollment = call("/api/enrollments", "POST", student, data, expect=201)
            self.assertEqual(call("/api/enrollments", "POST", student, data, expect=201)["id"], enrollment["id"])
            path = f"/api/enrollments/{enrollment['id']}"
            call(f"{path}/learn", token=another, expect=404)
            self.assertEqual(call(f"{path}/learn", token=student)["course"]["lessons"][0]["content"],
                             "Content for First lesson.")
            call(f"{path}/lessons/{uuid4()}", "PUT", student, expect=404)
            lesson_paths = [f"{path}/lessons/{lesson['id']}" for lesson in course["lessons"]]
            self.assertEqual(call(lesson_paths[0], "PUT", student)["progress"], 50)
            self.assertEqual(call(lesson_paths[1], "PUT", student)["progress"], 100)
            self.assertEqual(call(lesson_paths[1], "PUT", student)["progress"], 100)
        finally:
            if RECOVERY:
                compose("up", "-d", "rabbitmq", "notifications")

        roster = f"/api/enrollments/roster/{course_id}"
        call(roster, token=student, expect=403)
        self.assertEqual(call(roster, token=teacher)[0]["student_name"], profile["name"])
        self.assertEqual(call(roster, token=teacher)[0]["progress"], 100)

        def notifications_arrived():
            result = call("/api/notifications", token=student)
            return result if len(result["items"]) >= 2 else None

        inbox = eventual(notifications_arrived)
        self.assertCountEqual([item["title"] for item in inbox["items"]], ["Enrollment confirmed", "Course completed"])
        self.assertEqual(inbox["unread"], 2)
        mark = f"/api/notifications/{inbox['items'][0]['_id']}/read"
        call(mark, "PATCH", another, expect=404)
        call(mark, "PATCH", student, expect=204)
        self.assertEqual(call("/api/notifications", token=student)["unread"], 1)
        call("/api/notifications/read-all", "PATCH", student, expect=204)
        self.assertEqual(call("/api/notifications", token=student)["unread"], 0)

        if RECOVERY:
            compose("up", "-d", "--force-recreate", "postgres", "mongodb", "rabbitmq")
            eventual(lambda: call(roster, token=teacher)[0]["progress"] == 100)
            restored = eventual(notifications_arrived)
            self.assertEqual(restored["unread"], 0)
            self.assertEqual(len(restored["items"]), 2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recovery", action="store_true", help="Interrupt and recreate services in the local stack.")
    RECOVERY = parser.parse_args().recovery
    unittest.main(argv=[__file__], verbosity=2)
