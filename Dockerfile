FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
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
