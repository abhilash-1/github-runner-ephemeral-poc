#!/bin/bash

set -e

cd /home/runner/actions-runner

echo "Configuring Ephemeral Runner..."

./config.sh \
  --url "$GITHUB_URL" \
  --token "$RUNNER_TOKEN" \
  --name "$RUNNER_NAME" \
  --unattended \
  --replace \
  --ephemeral

echo "Starting Ephemeral Runner..."

exec ./run.sh
