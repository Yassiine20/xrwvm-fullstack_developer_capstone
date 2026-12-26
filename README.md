# Cars Dealership

[![Cars Dealership CI](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/actions/workflows/ci.yml/badge.svg)](https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone/actions/workflows/ci.yml)

Browse 50 dealerships, filter by state and read customer reviews. Register or log in to write a purchase review. Each review displays its author's name, vehicle details and sentiment.

This IBM full-stack capstone runs on a local computer. It needs no course IDE, cloud account or external sentiment API.

## Run with Docker Compose

Install Docker Engine or Docker Desktop with Compose v2.20 or newer, Bash, OpenSSL and Python 3. The first build downloads the base images and dependencies.

```bash
git clone https://github.com/Yassiine20/xrwvm-fullstack_developer_capstone.git
cd xrwvm-fullstack_developer_capstone
./scripts/start_local.sh
./scripts/generate_assessment_evidence.sh
```

Open [Cars Dealership](http://127.0.0.1:8000/), [the directory](http://127.0.0.1:8000/dealers) or [Django admin](http://127.0.0.1:8000/admin/). The startup script creates a random secret in the ignored root `.env`, runs migrations and creates the local admin. The evidence script registers a demonstration customer and tests the real APIs. Use the local, owner-only files `.local/root.json` and `.local/driver_demo.json` to look up the respective credentials. Keep these files private.

```bash
docker compose ps
docker compose logs --tail 50 web api sentiment
docker compose stop
docker compose up -d --wait
```

Use `./scripts/start_local.sh` again after source changes. Named Docker volumes retain SQLite and MongoDB across restarts. Removing those volumes erases the corresponding records. Use the default ports when collecting evidence.

## Architecture

| Service | Implementation | Location |
|---|---|---|
| web | Django 5.2, Gunicorn, WhiteNoise, React 18 and React Router | [Port 8000](http://127.0.0.1:8000/) |
| api | Node.js 24, Express, Mongoose | [Port 3030](http://127.0.0.1:3030/health) |
| mongo_db | MongoDB 8, dealership and review collections | Internal port 27017 |
| sentiment | Flask, Gunicorn and NLTK VADER with the bundled lexicon | [Port 5050](http://127.0.0.1:5050/analyze/Fantastic%20services) |

The web image builds React and serves it alongside Django templates on the same origin. Django manages authentication, session cookies and CSRF protection. SQLite stores accounts, sessions, five makes and 110 model-year records derived from the inventory. Node imports the 50 seed dealers and 50 original reviews by ID without replacing later submissions. Django sends review text to Flask when reading reviews. The browser contacts Django only.

Compose sets `backend_url=http://api:3030`, `sentiment_analyzer_url=http://sentiment:5050` and `MONGODB_URI=mongodb://mongo_db:27017/dealershipsDB`. Only the host loopback interface publishes HTTP ports. Keep the Node service private in a hosted deployment because Django enforces reviewer identity.

## Application routes

Use `/about`, `/contact`, `/login`, `/register`, `/dealers?state=Kansas`, `/dealer/15` and `/postreview/15`. Dealer 8 is in Topeka. Dealer 15 has seeded reviews. The sample team and contact details are fictional. About uses [three](https://images.unsplash.com/photo-1494790108377-be9c29b29330) [stock](https://images.unsplash.com/photo-1500648767791-00dcc994a43e) [portraits](https://images.unsplash.com/photo-1531123897727-8f129e1688ce) from Unsplash.

| Method | Path under `/djangoapp/` | Result |
|---|---|---|
| GET | `session` | Current identity and CSRF cookie |
| POST | `register`, `login` | Authenticated username and name fields |
| POST or GET | `logout` | Ends the Django session |
| GET | `get_dealers`, `get_dealers/Kansas` | All dealers or dealers in one state |
| GET | `dealer/15`, `reviews/dealer/15` | Dealer details or reviews with sentiment |
| POST | `add_review` | Saves a review under the authenticated identity |
| GET | `get_cars`, `analyze/Fantastic%20services` | Makes and models, or sentiment |
| GET | `health` | Checks access to the migrated car database |

For JSON POSTs, get a session first, keep the cookie jar and send the current CSRF cookie as `X-CSRFToken`. Django rotates it at login. See [the cURL runner](scripts/api_evidence.py).

## Development and verification

The tested host used Ubuntu 24.04.5 LTS, Python 3.12.3, Node 24.22.1, npm 11.16.0, Docker 29.10.2 and Compose 5.8.1. The following optional checks require Python with venv support, Node and npm. On Ubuntu the venv package is `python3-venv`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r server/requirements.txt -r server/djangoapp/microservices/requirements.txt -r scripts/requirements-qa.txt
npm ci --prefix server/frontend
npm ci --prefix server/database
npm run lint --prefix server/frontend
npm run lint --prefix server/database
CI=true npm run build --prefix server/frontend
ruff check server scripts
(cd server && python manage.py check && python manage.py makemigrations --check --dry-run && python manage.py test)
kubernetes-validate --strict k8s/deployment.yaml
```

For the Node integration test, run a separate disposable MongoDB on a free loopback port 27017. The test uses its own random database and removes only that database.

```bash
docker run -d --rm --name cars-test-db -p 127.0.0.1:27017:27017 mongo:8.0
npm test --prefix server/database
docker stop cars-test-db
```

For Django's development server, stop just the Compose web service after building React. The other two HTTP services remain available on loopback. The host uses a separate SQLite database, `server/db.sqlite3`.

```bash
docker compose stop web
source .venv/bin/activate
python server/manage.py migrate
./scripts/run_django.sh
```

Stop the development server with Ctrl+C before starting Compose web again. The runner saves real terminal output in `assessment_evidence/django_server`.

## Assessment and deployment

With Compose running, regenerate the cURL evidence using `./scripts/generate_assessment_evidence.sh`. To capture full browser windows on Linux, install Xvfb, xauth and Playwright in the QA environment. Use an installed Brave browser or run `python -m playwright install chromium`. Run `./scripts/capture_screenshots.sh`. Each browser pass registers a test account and submits one review.

The [workflow](.github/workflows/ci.yml) runs on pushes to main, pull requests and manual dispatch. From a pushed commit, `.venv/bin/python scripts/github_evidence.py` records successful run and step results. Evidence stays local and out of Git.

For hosted deployment, follow [personal IBM Cloud, Kubernetes and alternative hosting instructions](DEPLOYMENT.md). Only the web service should receive public traffic. The workflow runs verification and leaves cloud provisioning to the account owner.

- [Assessment tracker](ASSESSMENT_TRACKER.md)
- [Submission guide](SUBMISSION_GUIDE.md)
- [Remaining manual steps](MANUAL_STEPS.md)
