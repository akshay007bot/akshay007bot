FROM python:3.12-slim
# Standard library only: no packages to install or keep updated.
WORKDIR /app
COPY ops ./ops
# Runs as www-data (uid 33), the same user WordPress tools use, so it can read the API key file.
RUN mkdir -p /data && chown www-data:www-data /data
USER www-data
ENV PYTHONUNBUFFERED=1
HEALTHCHECK --interval=60s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/healthz',timeout=4)"
CMD ["python", "-m", "ops.main"]
