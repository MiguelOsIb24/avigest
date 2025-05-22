#!/usr/bin/env bash
# exit on error
set -o errexit

# Install Python dependencies
pip install -r requirements.txt

# Optional: Run migrations or database setup commands
# python -m flask db upgrade
