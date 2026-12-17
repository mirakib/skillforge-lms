# Install wheels in a build image that includes pip.
FROM dhi.io/python:3.13-debian13-dev AS build
WORKDIR /build
COPY services/common/requirements.txt requirements-common.txt
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m pip install \
      --disable-pip-version-check \
      --only-binary=:all: \
      --target /opt/deps \
      --requirement requirements-common.txt

FROM dhi.io/python:3.13-debian13
LABEL org.opencontainers.image.description="LearnHub courses rollback drill #660799"
ENV PYTHONPATH=/opt/deps:/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY --from=build /opt/deps /opt/deps
COPY services/common/ ./common/
COPY services/courses/main.py services/courses/demo_courses.py ./
COPY services/courses/migrations/ ./migrations/

USER 65532:65532
ENTRYPOINT ["python", "-m", "uvicorn"]
CMD ["main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--timeout-graceful-shutdown", "8"]
