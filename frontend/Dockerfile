# ============================================================================
# SentixPredict — Frontend Dockerfile
# React 18 + TypeScript + Vite
# Build multi-étapes : build → nginx
# ============================================================================

# ── Étape 1 : Build ─────────────────────────────────────────────────────────
FROM node:20-alpine AS builder

LABEL project="SentixPredict"
LABEL component="frontend-builder"

WORKDIR /app

# Installer les dépendances
COPY package*.json ./
RUN npm ci --silent

# Copier le code source
COPY . .

# Build production
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=${VITE_API_URL}

RUN npm run build

# ── Étape 2 : Serve via nginx ────────────────────────────────────────────────
FROM nginx:alpine AS production

LABEL project="SentixPredict"
LABEL component="frontend"

# Copier le build
COPY --from=builder /app/dist /usr/share/nginx/html

# Configuration nginx pour React Router (SPA)
RUN echo 'server { \
    listen 3000; \
    root /usr/share/nginx/html; \
    index index.html; \
    location / { \
        try_files $uri $uri/ /index.html; \
    } \
    location /health { \
        return 200 "ok"; \
        add_header Content-Type text/plain; \
    } \
}' > /etc/nginx/conf.d/default.conf

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:3000/health || exit 1

CMD ["nginx", "-g", "daemon off;"]
