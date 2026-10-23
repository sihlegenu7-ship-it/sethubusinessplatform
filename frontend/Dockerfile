# syntax=docker/dockerfile:1
# Vue/Vite frontend for Sethu's Studio: build with Node, serve the static files with Nginx.

FROM node:24-alpine AS build
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# VITE_* values are compiled into the JavaScript bundle and visible to every visitor:
# only pass public values here, never secrets.
# VITE_API_BASE_URL must be the API URL as seen from the visitor's browser
# (e.g. http://localhost:8002/api locally, https://<service>.onrender.com/api when hosted).
ARG VITE_API_BASE_URL
ARG VITE_STUDIO_WHATSAPP_NUMBER=""
RUN test -n "$VITE_API_BASE_URL" || { echo "Build argument VITE_API_BASE_URL is required." >&2; exit 1; }
RUN npm run build

FROM nginx:stable-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
