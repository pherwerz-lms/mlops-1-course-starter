FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/

# scikit-learn needs the OpenMP library of the system for its boosting models.
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache

COPY parcels ./parcels
# The folder model/ is there only if you want the model inside the image. See export_model.py.
COPY mode[l] ./model/

RUN useradd --create-home app && mkdir /data && chown app /data
USER app

ENV PATH="/app/.venv/bin:$PATH" PREDICTION_LOG=/data/predictions.db MLFLOW_DISABLE_TELEMETRY=true
EXPOSE 8000
CMD ["uvicorn", "parcels.service:app", "--host", "0.0.0.0", "--port", "8000"]
