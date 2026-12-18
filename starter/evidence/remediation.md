# Q6 remediation

| Finding | Risk | Fix |
|---|---|---|
| Python 3.9, unpinned OS packages, build tools in runtime image | Unsupported/vulnerable runtime and a larger attack surface | Multi-stage Python 3.12 slim image; only virtual environment and application enter runtime |
| Source copied before dependency install; pip cache retained | Poor layer caching and unnecessary image size | Copy requirements before source and disable pip cache |
| Default-looking webhook in image | Secret disclosure pattern | Runtime requires `SLACK_WEBHOOK_URL`; no credential is baked in |
| Container ran as root; tools such as vim installed | Container escape blast radius and extra CVEs | UID/GID 10001, no shell, no package manager/tools in final image |
| Mutable `latest` image and static AWS keys in CI | Untraceable release and credential theft | SHA tag, GitLab OIDC role, scan gate before ECR push, manual protected-branch deploy |

## Run evidence

Run after Docker access is available:

```text
docker build -t invoicesvc:TJ-9Q4R7 app/
docker image inspect invoicesvc:TJ-9Q4R7 --format '{{.Size}}'
docker run --rm --entrypoint id invoicesvc:TJ-9Q4R7
docker run -d --name invoicesvc-proof -p 8090:8090 -e SLACK_WEBHOOK_URL=dummy -e RELEASE_ID=TJ-9Q4R7 invoicesvc:TJ-9Q4R7
curl -s http://127.0.0.1:8090/version
```

Actual output is intentionally not fabricated; it must be appended after executing these commands.
