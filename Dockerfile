FROM python:3.11-slim

# Lấy binary uv chính thức từ Astral
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PORT=5000

WORKDIR /app

# Cài libgomp1 cần cho OpenMP (scikit-learn / shap) trên Linux
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Cài dependencies từ lockfile trước để tận dụng Docker layer cache
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Copy toàn bộ mã nguồn, models/ và data/
COPY . .

EXPOSE 5000

# 1 worker + 4 threads để tránh nạp trùng 5 mô hình ML & SHAP nhiều lần vào RAM
CMD ["sh", "-c", "uv run --no-sync gunicorn --bind 0.0.0.0:${PORT:-5000} --workers 1 --threads 4 --timeout 120 app:app"]
