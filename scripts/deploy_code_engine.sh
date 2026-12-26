#!/usr/bin/env bash
# First deployment to an existing personal Code Engine project. May incur charges.
set -euo pipefail
cd "$(dirname "$0")/.."
ibmcloud ce project current
repo=https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone
sha=$(git rev-parse HEAD)
umask 077
work=$(mktemp -d)
trap 'rm -f "$work/mongo" "$work/django"; rmdir "$work"' EXIT
read -rsp 'MongoDB URI including database name (hidden): ' uri
echo
[[ "$uri" =~ ^mongodb(\+srv)?://.+/[^?]+ ]] || { echo "Missing MongoDB database"; exit 1; }
printf 'MONGODB_URI=%s\n' "$uri" > "$work/mongo"
unset uri
printf 'DJANGO_SECRET_KEY=%s\n' "$(openssl rand -hex 48)" > "$work/django"
ibmcloud ce secret create --name cars-mongo --from-env-file "$work/mongo"
ibmcloud ce secret create --name cars-django --from-env-file "$work/django"
deploy() {
  local name="$1" context="$2" port="$3" visibility="$4"
  shift 4
  ibmcloud ce app create --name "$name" --build-source "$repo" --build-commit "$sha" \
    --build-context-dir "$context" --build-strategy dockerfile --port "$port" \
    --visibility "$visibility" --min-scale 0 --max-scale 1 --cpu 0.5 --memory 1G \
    --wait --wait-timeout 1200 "$@"
}
deploy cars-api server/database 3030 project --env-from-secret cars-mongo
deploy cars-sentiment server/djangoapp/microservices 5050 project
api=$(ibmcloud ce app get --name cars-api --output project-url)
sentiment=$(ibmcloud ce app get --name cars-sentiment --output project-url)
deploy cars-web server 8000 public --env-from-secret cars-django \
  --env "backend_url=$api" --env "sentiment_analyzer_url=$sentiment" \
  --env HTTPS_PROXY_TRUSTED=1
url=$(ibmcloud ce app get --name cars-web --output url)
host=${url#https://}
ibmcloud ce app update --name cars-web --env "DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,${host%/}" \
  --env "CSRF_TRUSTED_ORIGINS=${url%/}" --wait
curl -fsS --retry 4 --retry-all-errors "${url%/}/djangoapp/get_dealers/Kansas" |
  python3 -c 'import json,sys; assert json.load(sys.stdin)["dealers"][0]["city"]=="Topeka"'
printf 'Public URL to verify in a browser: %s\n' "$url"
