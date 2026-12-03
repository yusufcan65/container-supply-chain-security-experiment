
FROM python:3.12-alpine

ARG APP_VERSION=1.0.0
ENV APP_VERSION=${APP_VERSION}

WORKDIR /app

COPY app/server.py /app/server.py

USER 10001:10001

EXPOSE 8080

CMD ["python", "-u", "/app/server.py"]
