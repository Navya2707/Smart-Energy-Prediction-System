FROM python:3.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-docker.txt .

# Install application dependencies except XGBoost.
RUN grep -v "^xgboost==" requirements-docker.txt > requirements-base.txt

RUN pip install --no-cache-dir -r requirements-base.txt

# Install XGBoost without automatically installing its NVIDIA dependency.
COPY wheels/xgboost-3.2.0-py3-none-manylinux_2_28_x86_64.whl /tmp/xgboost-3.2.0-py3-none-manylinux_2_28_x86_64.whl

RUN pip install --no-cache-dir --no-deps /tmp/xgboost-3.2.0-py3-none-manylinux_2_28_x86_64.whl

COPY . .

EXPOSE 8000
EXPOSE 8501

CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]