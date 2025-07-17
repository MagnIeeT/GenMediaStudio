#!/bin/bash
set -e

# 1. Set the cutoff date to 30 days ago in ISO 8601 format.
# The '-v-2d' flag is for macOS/BSD date command.
echo "Setting cutoff date to 2 days ago..."
CUTOFF_DATE=$(date -v-2d +%Y-%m-%dT%H:%M:%SZ)
echo "Cutoff date: $CUTOFF_DATE"

# 2. List all artifacts, filter by name and date, then delete.
echo "Finding and deleting 'playwright-report' artifacts older than $CUTOFF_DATE..."
gh api --paginate repos/pauldatta/GenMediaStudio/actions/artifacts | \
  jq -r --arg cutoff_date "$CUTOFF_DATE" '.artifacts[] | select(.name == "playwright-report" and .created_at < $cutoff_date) | .id' | \
  xargs -I {} gh api repos/pauldatta/GenMediaStudio/actions/artifacts/{} -X DELETE

echo "Cleanup complete."

