
#!/bin/bash
set -e

cd /home/runner/actions-runner

echo "Configuring Ephemeral Runner..."
echo "Runner name: $RUNNER_NAME"
echo "Runner labels: $RUNNER_LABELS"

./config.sh \
  --url "$GITHUB_URL" \
  --token "$RUNNER_TOKEN" \
  --name "$RUNNER_NAME" \
  --labels "$RUNNER_LABELS" \
  --unattended \
  --ephemeral

echo "Starting Ephemeral Runner..."

exec ./run.sh
