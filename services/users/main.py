import base64
import hashlib
import hmac
import os
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, HTTPException
from pydantic import BaseModel, EmailStr, StringConstraints
from sqlalchemy import text

from common.demo import INSTRUCTOR_ID, STUDENT_ID
from common.platform import create_app, engine, identity, issue_token

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)]
Password = Annotated[str, StringConstraints(min_length=10, max_length=128)]


class Credentials(BaseModel):
    email: EmailStr
    password: Password


class Profile(BaseModel):
    name: Name


class Registration(Credentials, Profile):
    pass


def password_hash(password, salt=None):
    salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=1, maxmem=64 * 1024**2)
    return base64.b64encode(salt + digest).decode("ascii")


dummy_hash = password_hash("Dummy comparison only")
public_fields = "id, name, email, role"


def insert_user(connection, user_id, email, name, password, role):
    return connection.execute(
        text(f"""INSERT INTO users (id, email, name, password_hash, role)
                 VALUES (:id, :email, :name, :password, :role)
                 ON CONFLICT (email) DO NOTHING RETURNING {public_fields}"""),
        {"id": user_id, "email": email.lower(), "name": name,
         "password": password_hash(password), "role": role},
    ).mappings().first()


def seed():
    password = os.getenv("DEMO_PASSWORD")
    if not password:
        return
    if not 10 <= len(password) <= 128:
        raise RuntimeError("DEMO_PASSWORD must contain 10–128 characters")
    with engine.begin() as connection:
        insert_user(connection, INSTRUCTOR_ID, "instructor@learnhub.example.com", "Morgan Taylor", password, "instructor")
        insert_user(connection, STUDENT_ID, "student@learnhub.example.com", "Alex Morgan", password, "student")


app = create_app(seed=seed)


@app.post("/api/users/register", status_code=201)
def register(data: Registration):
    with engine.begin() as connection:
        user = insert_user(connection, uuid4(), data.email, data.name, data.password, "student")
        if user is None:
            raise HTTPException(409, "An account already uses that email.")
    return {"token": issue_token(user), "user": dict(user)}


@app.post("/api/users/login")
def login(data: Credentials):
    with engine.connect() as connection:
        user = connection.execute(
            text("SELECT * FROM users WHERE email = :email"), {"email": data.email.lower()},
        ).mappings().first()
    saved = user["password_hash"] if user else dummy_hash
    valid = hmac.compare_digest(saved, password_hash(data.password, base64.b64decode(saved)[:16]))
    if not (valid and user):
        raise HTTPException(401, "Email or password is incorrect.")
    return {"token": issue_token(user), "user": {key: user[key] for key in public_fields.split(", ")}}


@app.get("/api/users/me")
def profile(user: Annotated[dict, Depends(identity)]):
    with engine.connect() as connection:
        row = connection.execute(
            text(f"SELECT {public_fields} FROM users WHERE id = :id"), {"id": user["sub"]},
        ).mappings().first()
    if row is None:
        raise HTTPException(404, "Account not found.")
    return dict(row)


@app.patch("/api/users/me")
def update_profile(data: Profile, user: Annotated[dict, Depends(identity)]):
    with engine.begin() as connection:
        row = connection.execute(
            text(f"UPDATE users SET name = :name WHERE id = :id RETURNING {public_fields}"),
            {"name": data.name, "id": user["sub"]},
        ).mappings().first()
    if row is None:
        raise HTTPException(404, "Account not found.")
    return dict(row)
