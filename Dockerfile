FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
# Read-only demo corpus: RepoPilot's own source and the sample project (used when REP_PILOT_DEMO_MODE=true).
COPY pyproject.toml README.md /demo/repopilot/
COPY src /demo/repopilot/src
COPY docs /demo/repopilot/docs
COPY examples/sample_repo /demo/sample_repo
RUN pip install --no-cache-dir .
RUN useradd --create-home --uid 10001 appuser && mkdir -p /data && chown -R appuser:appuser /data /app
USER appuser
ENV REP_PILOT_DATA_DIR=/data
EXPOSE 8000
CMD ["sh", "-c", "case \"${REP_PILOT_DEMO_MODE:-}\" in 1|true|yes|on) ;; *) if [ -z \"$REP_PILOT_API_TOKEN\" ]; then echo \"REP_PILOT_API_TOKEN is required for container use\" >&2; exit 1; fi;; esac; exec uvicorn repopilot.api:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
