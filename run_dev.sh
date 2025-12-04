#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

echo "🔍 Checking Database Schema..."
# Generate migrations if there are changes (will skip if empty)
uv run reflex db makemigrations --message "Auto-migration" || true

# Apply migrations
uv run reflex db migrate

echo "🚀 Starting Finance Tracker..."
uv run reflex run
