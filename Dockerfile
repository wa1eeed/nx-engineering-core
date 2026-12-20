FROM node:24-bookworm-slim AS ui
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
WORKDIR /app/console/vps
COPY console/vps/package*.json ./
RUN npm ci --no-audit --no-fund
COPY . /app
RUN sh build.sh
FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* && useradd -m -u 10001 office && mkdir /data /projects && chown office /data
WORKDIR /app
COPY scripts scripts
COPY registry registry
COPY roles roles
COPY skills skills
COPY profiles profiles
COPY docs/RELEASE_QUEUE.md docs/
COPY VERSION .
COPY --from=ui /app/console/vps/public console/vps/public
USER office
VOLUME /data
ARG NX_REVISION=unknown
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 NX_REVISION=$NX_REVISION
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health',timeout=3)"
CMD ["python","scripts/nx_office.py"]
