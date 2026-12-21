FROM dhi.io/python:3.13-debian13-dev AS build
WORKDIR /build
COPY requirements.txt .
RUN python -m pip install --disable-pip-version-check --only-binary=:all: \
    --target /opt/deps --requirement requirements.txt

FROM dhi.io/python:3.13-debian13
ENV PYTHONPATH=/opt/deps:/job \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /job
COPY --from=build /opt/deps /opt/deps
COPY run.py .
USER 65532:65532
ENTRYPOINT ["python", "/job/run.py"]
