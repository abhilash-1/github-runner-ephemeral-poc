
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

# Install required packages
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    git \
    jq \
    unzip \
    tar \
    sudo \
    ca-certificates \
    docker.io \
    libicu74 \
    && rm -rf /var/lib/apt/lists/*

# Create runner user
RUN useradd -m -s /bin/bash runner

# Create runner working directory
WORKDIR /home/runner/actions-runner

# Download GitHub Actions Runner for ARM64
ARG RUNNER_VERSION=2.331.0

RUN curl -fL \
    -o actions-runner.tar.gz \
    https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-linux-arm64-${RUNNER_VERSION}.tar.gz \
    && tar xzf actions-runner.tar.gz \
    && rm actions-runner.tar.gz

# Set permissions
RUN chown -R runner:runner /home/runner

# Install Azure CLI
RUN curl -sL https://aka.ms/InstallAzureCLIDeb | bash

# Copy startup script
COPY entrypoint.sh /entrypoint.sh

RUN chmod +x /entrypoint.sh

USER runner

ENTRYPOINT ["/entrypoint.sh"]
