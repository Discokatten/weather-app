FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080

WORKDIR /server

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Create the unprivileged application user.
RUN groupadd --gid 1000 app && \
    useradd --uid 1000 --gid 1000 --no-create-home app && \
    chown app:app /server

COPY --chown=app:app . .
USER app

EXPOSE 8080

CMD ["sh", "-c", "exec gunicorn -w 1 --threads 4 -b 0.0.0.0:${PORT} server:app"]