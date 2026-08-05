#!/usr/bin/env bash
# Initializes a fresh state/ directory for a new project run.
set -euo pipefail
mkdir -p state/checkpoints
[ -f state/token_ledger.csv ] || echo "node_id,tokens_used,model_used,timestamp" > state/token_ledger.csv
echo "state/ initialized"
