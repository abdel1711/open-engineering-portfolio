FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
# Apply the Debian security versions available at the V7 review.
RUN apt-get update && apt-get install -y --no-install-recommends --only-upgrade \
    libc-bin=2.41-12+deb13u6 libc6=2.41-12+deb13u6 \
    libssl3t64=3.5.10-1~deb13u1 openssl=3.5.10-1~deb13u1 \
    openssl-provider-legacy=3.5.10-1~deb13u1 libzstd1=1.5.7+dfsg-1+deb13u1 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.lock.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock.txt
COPY . .
RUN useradd --create-home lab
USER lab
CMD ["python", "-B", "validate.py"]
