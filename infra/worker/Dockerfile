# Worker image: MLT (melt) + ffmpeg + Python + the mltforge harness.
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends melt ffmpeg python3 python3-pip ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY mltforge ./mltforge
RUN pip install --no-cache-dir --break-system-packages -e ".[dev]"
COPY . .

CMD ["mltforge", "--help"]
