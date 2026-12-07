# OGP images of the articles (og/generate.py -> static/og/)
FROM python:3.13-slim AS og
COPY og/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY og /project/og
COPY content /project/content
WORKDIR /project
RUN python3 og/generate.py

FROM ghcr.io/getzola/zola:v0.23.6 AS builder

LABEL version="0.0.1"
LABEL description="Ultra-Coins Blog"
LABEL maintainer="Ultra-Coins"

COPY . /project
COPY --from=og /project/static/og /project/static/og
WORKDIR /project
RUN ["/zola", "build"]

FROM nginx:alpine
COPY ./nginx/nginx.conf /etc/nginx/nginx.conf
COPY --from=builder /project/public /usr/share/nginx/html
EXPOSE 80
