#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p assessment_evidence
python -u server/manage.py runserver 127.0.0.1:8000 --noreload 2>&1 | tee assessment_evidence/django_server
