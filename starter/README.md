# invoicesvc

A small FastAPI service that accepts an invoice and posts a notice to a Slack
channel. The Slack call is stubbed, so the service needs no network and no
real webhook.

| Path | Used in |
|---|---|
| nginx/ | Q2 |
| app/Dockerfile, ci/.gitlab-ci.yml | Q6 |
| terraform/ | Q7 |
| k8s/ | Q8 |

## Application settings
| Variable | Default | Meaning |
|---|---|---|
| SLACK_WEBHOOK_URL | none (required) | Webhook URL. Any dummy value works locally |
| WARM_CACHE_MB | 200 | Memory the service holds. Do not change |
| RELEASE_ID | unset | Your release id, shown by /version |

Endpoints: GET /health, GET /ready, GET /version, GET /metrics,
POST /invoice (JSON: {"customer": "acme", "amount": 1200}).
The app listens on port 8090.

The pipeline file is ci/.gitlab-ci.yml. Move it to the repository root when you
use it.

## Local verification

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r app/requirements.txt pytest httpx
pytest app/test_app.py

docker build -t invoicesvc:TJ-9Q4R7 app/
docker run --rm -p 8090:8090 -e SLACK_WEBHOOK_URL=dummy -e RELEASE_ID=TJ-9Q4R7 invoicesvc:TJ-9Q4R7
curl http://127.0.0.1:8090/version
```

For the Nginx path, run `docker compose -f nginx/docker-compose.yaml up --build` and curl `http://127.0.0.1:8081/version`.

Terraform is syntax-only checked locally; it does not need an AWS account:

```sh
terraform -chdir=terraform init -backend=false
terraform -chdir=terraform fmt -check
terraform -chdir=terraform validate
```

The Kubernetes manifests expect a pre-existing, permitted local cluster and an image loaded into it. This submission intentionally does not create a k3s cluster and does not use the configured external EKS context. See `evidence/k8s-log.md` for the safe validation commands and static fixes.

`k8s/secret.example.yaml` has a local dummy token only. Use a secret manager/CI for any real deployment. The Cloudflare ranges in the Nginx file are representative; automate synchronization with Cloudflare's published list before production.
