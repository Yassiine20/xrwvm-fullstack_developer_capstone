#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
mkdir -p .local assessment_evidence/screenshots
if [[ ! -f .env && -z "${DJANGO_SECRET_KEY:-}" ]]; then
  printf 'DJANGO_SECRET_KEY=%s\n' "$(openssl rand -hex 48)" > .env
fi
docker compose up -d --build --wait --wait-timeout 240
if [[ ! -e .local/root.json ]]; then
  python3 -c 'import json,secrets;print(json.dumps(dict(userName="root",password=secrets.token_urlsafe(28))))' > .local/root.json
fi
docker compose exec -T web python manage.py shell -c '
import json, sys
from django.contrib.auth.models import User
credentials = json.load(sys.stdin)
user = User.objects.filter(username="root").first()
if user is None:
    User.objects.create_superuser("root", "root@example.com", credentials["password"])
elif not user.is_superuser or not user.check_password(credentials["password"]):
    raise SystemExit("Existing root account differs. Its password was left unchanged.")
' < .local/root.json
docker compose ps
# Keep a development-server transcript if one was captured separately.
if [[ ! -s assessment_evidence/django_server ]]; then
  docker compose logs --no-color web > assessment_evidence/django_server
fi
