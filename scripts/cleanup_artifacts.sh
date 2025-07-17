#!/bin/bash
set -e

# This script finds and deletes all GitHub Actions artifacts named 'playwright-report'.
echo "Finding and deleting all 'playwright-report' artifacts..."
gh api --paginate repos/pauldatta/GenMediaStudio/actions/artifacts | \
  jq -r '.artifacts[] | select(.name == "playwright-report") | .id' | \
  xargs -I {} bash -c 'echo "Deleting artifact with ID: {}"; gh api repos/pauldatta/GenMediaStudio/actions/artifacts/{} -X DELETE'

echo "Cleanup complete."

