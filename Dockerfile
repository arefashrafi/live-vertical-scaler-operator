FROM python:3.12-slim

WORKDIR /app

RUN cp /tmp/host-ca-bundle.crt /usr/local/share/ca-certificates/host-ca.crt && update-ca-certificates
ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt

COPY pyproject.toml uv.lock ./
RUN pip install --no-cache-dir uv && uv pip install --system --no-cache -r pyproject.toml

COPY .env .env.production
COPY main.py .
COPY src/ src/

CMD ["python", "main.py"]
