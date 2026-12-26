#!/usr/bin/env bash
# Requires an existing registry, a selected Kubernetes namespace and HTTPS routing.
set -euo pipefail
cd "$(dirname "$0")/.."
registry="${REGISTRY:?Set REGISTRY to a writable image registry namespace}"
tag=$(git rev-parse --short=12 HEAD)
kubectl config current-context
for name in api sentiment web; do
  case "$name" in
    api) context=server/database ;;
    sentiment) context=server/djangoapp/microservices ;;
    web) context=server ;;
  esac
  docker build -t "$registry/cars-$name:$tag" "$context"
  docker push "$registry/cars-$name:$tag"
done
# Auto-create an OpenShift route only when an existing ingress hostname was not supplied.
if [ -z "${PUBLIC_HOST:-}" ]; then
  if ! kubectl get route cars-web >/dev/null 2>&1; then
    kubectl create -f - <<'ROUTE'
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: cars-web
spec:
  to:
    kind: Service
    name: cars-web
  port:
    targetPort: http
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
ROUTE
  fi
  PUBLIC_HOST=$(kubectl get route cars-web -o jsonpath='{.spec.host}')
fi
: "${PUBLIC_HOST:?Supply your authorized ingress hostname}"
if ! kubectl get secret cars-web-config >/dev/null 2>&1; then
  config=$(mktemp)
  trap 'unlink "$config"' EXIT
  printf 'DJANGO_SECRET_KEY=%s\nDJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,%s\nCSRF_TRUSTED_ORIGINS=https://%s\nHTTPS_PROXY_TRUSTED=1\n' \
    "$(openssl rand -hex 48)" "$PUBLIC_HOST" "$PUBLIC_HOST" > "$config"
  kubectl create secret generic cars-web-config --from-env-file="$config"
fi
sed -E "s#image: cars-(api|sentiment|web):local#image: $registry/cars-\1:$tag#g" k8s/deployment.yaml | kubectl apply -f -
for name in mongo api sentiment web; do
  kubectl rollout status deployment/cars-"$name" --timeout=5m
done
curl -fsS "https://$PUBLIC_HOST/djangoapp/get_dealers/Kansas" |
  python3 -c 'import json,sys; assert json.load(sys.stdin)["dealers"][0]["city"]=="Topeka"'
printf 'Public URL to verify in a browser: https://%s\n' "$PUBLIC_HOST"
