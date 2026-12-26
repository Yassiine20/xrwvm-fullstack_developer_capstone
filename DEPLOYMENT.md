# Deploying Cars Dealership

The local stack is the tested baseline. The supplied rubric asks for a working public deployment and four screenshots. It does not name a required hosting provider in tasks 24–28. Check the live assessment for any additional IBM-specific requirement before using an alternative. A loopback URL cannot serve as public evidence.

No cloud deployment or cost has been authorized here. The following commands are for a personal account after you have reviewed quotas, billing and permissions. Keep the database and both microservices private. Only Django needs an internet-facing HTTPS URL.

## Personal IBM Cloud Code Engine

Use a personal IBM Cloud account with Code Engine project and source build permissions, a resource group, and a MongoDB database reachable from the project's egress network. Review [Code Engine pricing](https://cloud.ibm.com/docs/codeengine?topic=codeengine-pricing) and build/registry costs first. A free allowance does not cap charges. A compatible [Atlas free cluster](https://www.mongodb.com/docs/atlas/tutorial/deploy-free-tier-cluster/) is an option if the network allows it. Restrict database network access and grant the application user read/write access only to `dealershipsDB`. Supply the complete connection URI including that database in the hidden prompt.

Install the [IBM Cloud CLI](https://cloud.ibm.com/docs/cli?topic=cli-install-ibmcloud-cli). Run from the latest pushed main checkout. Select a region and resource group where your account can build and run apps. The example uses `us-south` and `Default`.

```bash
ibmcloud login --sso -r us-south
ibmcloud target -g Default
ibmcloud plugin install code-engine
ibmcloud ce project list
```

Select an existing project with `ibmcloud ce project select --name cars-capstone` if it already exists. To start with a new project after reviewing potential costs, run the following once.

```bash
ibmcloud ce project create --name cars-capstone
ibmcloud ce project select --name cars-capstone
```

For a first deployment in that project, run these commands.

```bash
./scripts/deploy_code_engine.sh
ibmcloud ce app list
ibmcloud ce app get --name cars-web --output url
```

The [deployment script](scripts/deploy_code_engine.sh) uses the [Code Engine CLI](https://cloud.ibm.com/docs/codeengine?topic=codeengine-cli) to create secrets, build the pushed Git commit with the three Dockerfiles, and set the two internal [project URLs](https://cloud.ibm.com/docs/codeengine?topic=codeengine-access-service). It sets the Django host and CSRF origin from the assigned HTTPS URL, then checks the Kansas response. It targets a fresh project. If interrupted, check existing app, build and secret names before retrying. Avoid printing secret values.

Code Engine uses ephemeral container storage. A single Django instance prevents concurrent replicas from seeing different SQLite databases, but scale-to-zero, replacement and redeployment can reset accounts and sessions. Register and gather evidence during the same active session. Reviews remain in the external MongoDB database. For durable SQLite use a volume-backed deployment such as the Kubernetes option below. Review usage and retire resources through your account after grading.

## Kubernetes with an existing registry and cluster

The [manifest](k8s/deployment.yaml) defines four Deployments, four cluster-internal Services, two ReadWriteOnce claims and three NetworkPolicies. Use a dedicated namespace, dynamic storage, a policy-capable network plugin, a registry that the cluster can pull from, and a trusted HTTPS proxy forwarding the original host and protocol. MongoDB relies on the private namespace and enforced ingress policy. Do not expose it to the internet. Check that the storage class supports the specified filesystem group. Single replicas and Recreate rollout strategy protect the volume-backed databases.

Select your context and namespace, sign Docker into the registry and set up a TLS ingress for service `cars-web` on port 8000. Supply hostnames without schemes. An OpenShift user who wants an edge route can leave PUBLIC_HOST unset and skip the second read.

```bash
kubectl config current-context
read -rp 'Writable registry and namespace: ' REGISTRY
read -rp 'Existing HTTPS ingress hostname: ' PUBLIC_HOST
export REGISTRY PUBLIC_HOST
./scripts/deploy_kubernetes.sh
kubectl get deployments,services,pvc
```

The script builds images, tags them with the Git revision, pushes them, generates a Django secret if needed, replaces local image tags in the manifest and waits for the rollout. The secret includes the public hostname. Update it when changing the ingress. Provisioning a registry, public ingress or storage may cost money.

## Alternative hosting

**Railway with Atlas** is the closest potential free fit. Check the [current Free plan](https://docs.railway.com/pricing/free-plan) and [pricing](https://docs.railway.com/pricing/plans) before deploying. Its three-service limit and one volume can fit this design if MongoDB is external. Trial network restrictions, idle sleep, dynamic outbound IPs or exhausted usage credits can interrupt grading. Use a database provider that supports a restricted connection from the chosen network.

1. Create a project with three services from this fork's main branch. Set each root directory to the corresponding Docker build context below and use its Dockerfile.
2. Give only `web` a generated HTTPS domain. Mount the persistent volume at `/data` and verify UID 10001 can write it. Keep one replica. Set the service port to 8000.
3. Configure [private networking](https://docs.railway.com/networking/private-networking) and set the variables below in the service settings. Use a new random Django secret generated locally with `openssl rand -hex 48`. Replace HOST with the generated domain. Do not store secrets in Git.
4. Verify the internal services are reachable, then run the browser checks below. Keep an eye on usage and any required plan upgrade.

| Service | Root | Service settings |
|---|---|---|
| api | `server/database` | `PORT=3030`, secret `MONGODB_URI` with database name |
| sentiment | `server/djangoapp/microservices` | `PORT=5050` |
| web | `server` | `PORT=8000`, `DJANGO_SECRET_KEY`, `HTTPS_PROXY_TRUSTED=1`, `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,HOST`, `CSRF_TRUSTED_ORIGINS=https://HOST`, `backend_url=http://api.railway.internal:3030`, `sentiment_analyzer_url=http://sentiment.railway.internal:5050` |

[Render Free](https://render.com/docs/free) sleeps on idle and discards filesystem changes, including SQLite accounts. Its free web services cannot receive private network requests. Exposing the unauthenticated Node writer publicly would bypass Django's review permissions. Use paid private services and a persistent disk only if you expressly choose to pay for them.

## Capture public evidence

From the local QA checkout, supply the real deployed base URL. The script opens the app in a fresh browser, verifies the directory and forms, creates a demo user, posts one review, reloads the page and verifies persistence. It writes the public URL only after the flow passes.

```bash
read -rp 'Deployed HTTPS base URL: ' PUBLIC_URL
./scripts/capture_screenshots.sh "$PUBLIC_URL"
```

If the cloud provider is still waking up, load the site and check service health before retrying. Check the final screenshots for the public address bar, username, dealership and new review. Keep the app accessible for assessment.
