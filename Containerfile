FROM docker.io/library/ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd

LABEL org.opencontainers.image.source="https://github.com/ets-log736/log736-images"
LABEL org.opencontainers.image.description="LOG736 course toolchain (Ubuntu 26.04 LTS, v3)"
LABEL org.opencontainers.image.title="LOG736 Toolchain v3"
LABEL org.opencontainers.image.version="26.04"

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8
ENV GOTOOLCHAIN=local

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        bash \
        build-essential \
        ca-certificates \
        curl \
        git \
        golang-go \
        iproute2 \
        iputils-ping \
        netcat-openbsd \
        nodejs \
        npm \
        openjdk-25-jdk-headless \
        python3 \
        python3-pip \
        python3-pytest \
        python3-venv \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /submission
