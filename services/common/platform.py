import json
import logging
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated
from uuid import UUID

import jwt
from alembic import command
from alembic.config import Config
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import OperationalError

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("learnhub")
service = os.environ["SERVICE_NAME"]
jwt_key = os.environ["JWT_SECRET"]
if len(jwt_key.encode()) < 32:
    raise RuntimeError("JWT_SECRET must contain at least 32 bytes")

engine = create_engine(
    URL.create(
        "postgresql+psycopg",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.getenv("DB_HOST", "postgres"),
        database=os.environ["DB_NAME"],
    ),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=2,
    pool_timeout=4,
    connect_args={"connect_timeout": 3, "options": "-c statement_timeout=5000 -c lock_timeout=4000"},
)
bearer = HTTPBearer(auto_error=False)


def log_event(event, **fields):
    log.info(json.dumps({"service": service, "event": event, **fields}))


def issue_token(user):
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": str(user["id"]), "role": user["role"], "iat": now,
         "exp": now + timedelta(hours=4), "iss": "learnhub-users", "aud": "learnhub"},
        jwt_key,
        algorithm="HS256",
    )


def identity(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    if credentials:
        try:
            claims = jwt.decode(
                credentials.credentials, jwt_key, algorithms=["HS256"], audience="learnhub",
                issuer="learnhub-users", options={"require": ["exp", "iat", "sub", "role"]},
            )
            claims["sub"] = UUID(claims["sub"])
            return claims
        except (jwt.InvalidTokenError, ValueError):
            pass
    raise HTTPException(401, "Sign in to continue.", headers={"WWW-Authenticate": "Bearer"})


def role(required):
    def check(user: Annotated[dict, Depends(identity)]):
        if user["role"] != required:
            raise HTTPException(403, f"This action requires the {required} role.")
        return user
    return Depends(check)


def create_app(seed=None, start_worker=None, ready_dependency=None):
    @asynccontextmanager
    async def lifespan(_app):
        config = Config()
        config.set_main_option("script_location", str(Path("/app/migrations")))
        # Serialize schema upgrades within this service's database.
        with engine.begin() as connection:
            connection.execute(text("SELECT pg_advisory_xact_lock(780113)"))
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
        if seed:
            seed()
        stop_worker = start_worker() if start_worker else None
        log_event("started")
        try:
            yield
        finally:
            if stop_worker:
                stop_worker()
            engine.dispose()

    app = FastAPI(title=f"LearnHub {service}", lifespan=lifespan, docs_url=None, redoc_url=None,
                  openapi_url=None, redirect_slashes=False)

    @app.middleware("http")
    async def request_log(request: Request, call_next):
        started = time.monotonic()
        response = await call_next(request)
        if not request.url.path.startswith("/health/"):
            log_event("request", method=request.method, path=request.url.path,
                      status=response.status_code, duration_ms=round((time.monotonic() - started) * 1000))
        return response

    @app.exception_handler(OperationalError)
    async def unavailable(_request, _exc):
        return JSONResponse({"detail": "Database temporarily unavailable."}, status_code=503)

    @app.get("/health/live")
    def live():
        return {"status": "live"}

    @app.get("/health/ready")
    def ready():
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        if ready_dependency:
            ready_dependency()
        return {"status": "ready"}

    return app
