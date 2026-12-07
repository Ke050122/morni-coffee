# ─────── 阶段一：构建前端 ───────
FROM node:20-alpine AS frontend
WORKDIR /fe
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# ─────── 阶段二：后端 + 托管前端 ───────
FROM python:3.11-slim AS backend
WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# 把前端构建产物放到后端 dist/，由 Flask 同服托管
COPY --from=frontend /fe/dist ./dist

# Render 通过 PORT 注入端口；本地缺省 5001。shell 形式以便展开 $PORT。
ENV PORT=5001
EXPOSE 5001

# gunicorn 生产 WSGI（workers 可通过 WEB_CONCURRENCY 覆盖）
CMD gunicorn --bind 0.0.0.0:$PORT --workers 2 --timeout 120 api_app:app
