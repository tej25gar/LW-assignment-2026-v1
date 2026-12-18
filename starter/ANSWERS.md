# Answers

## Q1 — backup stopped

1. Establish whether cron ran: `systemctl status cron` (Ubuntu) or `crond`; `journalctl -u cron --since '8 days ago'` (or `grep CRON /var/log/cron` on RHEL); then inspect the user's crontab with `crontab -l` and system schedules in `/etc/cron.*` and `/etc/crontab`.
2. The first three likely silent causes are: cron's minimal `PATH` cannot find `rclone`; its working directory and variables such as `HOME`, `RCLONE_CONFIG` and AWS/R2 credentials differ from an interactive shell; and its service account cannot read the source, config, or key file. I would run `sudo -u backup env -i PATH=/usr/bin:/bin /opt/invoicesvc/backup.sh` to reproduce that environment.
3. Change the crontab to capture both streams: `0 2 * * * /usr/bin/flock -n /var/lock/invoicesvc-backup.lock /opt/invoicesvc/backup.sh >>/var/log/invoicesvc-backup.log 2>&1`. Use absolute paths in the script and set `PATH`, `HOME`, and `RCLONE_CONFIG` explicitly.
4. `flock -n` above prevents concurrent runs; alert when it cannot acquire the lock.
5. Restore to an empty temporary directory, validate a representative checksum and open or query the restored backup: `rclone copy r2:bucket/backup/ /var/tmp/restore-test --checksum`. For a database, start a disposable Postgres and run an integrity/query check against the restored dump.
6. Make failure observable: send the job's non-zero exit (and missing-success heartbeat) to paging/monitoring. A daily success heartbeat with an alert if absent makes a week-long silent failure impossible.

## Q2 — Nginx

Faults fixed in `nginx/nginx.conf`: the upstream pointed to port 8000 although the application listens on 8090; the one-second read timeout produced 504s; proxy headers were absent; and client address handling trusted no controlled source. Cloudflare supplies the original address in `CF-Connecting-IP`. Nginx trusts that header only from Cloudflare IP ranges; additionally, the ALB security group must admit HTTPS only from those ranges so a caller cannot forge it. The ALB target-group health check should be `GET /health` on port 8090, accepting 200.

Test locally with `docker compose -f nginx/docker-compose.yaml up --build`, then `curl -i http://localhost:8081/health` and `curl -i http://localhost:8081/version`. In a Cloudflare test zone, verify the app receives the expected `X-Real-IP`; test an untrusted direct request separately and confirm it cannot reach the ALB.

## Q3 — personal cutover

I worked on migrating production application infrastructure to AWS while minimizing downtime. First, I assessed the existing infrastructure and reduced DNS TTL 24–48 hours before migration to make the cutover smoother. I prepared the AWS environment with VPC, EC2/ECS, ALB and RDS, then migrated the data using an initial backup followed by replication to keep it synchronized. Before switching traffic, I validated application health, database connectivity, SSL and performance. For cutover, I would use Route 53 weighted routing to gradually shift traffic from the old infrastructure to AWS while monitoring application errors, latency, database performance and CloudWatch metrics. I would keep the old infrastructure available until the new environment was stable and maintain a rollback plan in case of application failures or data inconsistency.

## Q4 — GitLab OIDC

The pipeline requests a GitLab ID token with audience `sts.amazonaws.com`, writes it to `AWS_WEB_IDENTITY_TOKEN_FILE`, and sets `AWS_ROLE_ARN`; AWS SDK/CLI exchanges it via `AssumeRoleWithWebIdentity`, so no AWS key is stored. Example trust policy:

```json
{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Federated":"arn:aws:iam::123456789012:oidc-provider/gitlab.example.com"},"Action":"sts:AssumeRoleWithWebIdentity","Condition":{"StringEquals":{"gitlab.example.com:aud":"sts.amazonaws.com","gitlab.example.com:sub":"project_path:group/invoicesvc:ref_type:branch:ref:main"}}}]}
```

Pinning `aud` prevents use of a token minted for another audience; pinning `sub` limits the role to this project and branch. A wildcard project subject would let any project able to mint a matching token on that GitLab issuer obtain this AWS role. This is a design answer; replace issuer, account, project and branch with real values.

## Q5 — availability

95.5% availability means approximately 32.4 hours of downtime in a 30-day month. I would measure availability using application health checks, successful API requests, monitoring metrics and production logs, considering critical service failures as downtime. The three biggest areas I would address are infrastructure failures by implementing Multi-AZ architecture and Auto Scaling, deployment-related failures through automated CI/CD and blue-green deployments, and database bottlenecks through query optimization, connection pooling and RDS Multi-AZ. To achieve 99.9% availability, I would introduce proactive CloudWatch monitoring and alerting, infrastructure redundancy, automated deployments with rollback capabilities, and a proper on-call and incident-management process to reduce both failures and recovery time.

## Q9 — alerts

Page: `sum(rate(invoicesvc_rejected_total[5m])) / clamp_min(sum(rate(invoicesvc_invoices_total[5m])) + sum(rate(invoicesvc_rejected_total[5m])), 1) > 0.20` for 10m. This signals a sustained client-visible invalid-invoice failure rate.

Page: `up{job="invoicesvc"} == 0` for 5m. This catches a missing scrape target, but should be paired with a black-box `/health` probe to catch the user path.

Ticket only: `increase(invoicesvc_invoices_total[24h]) == 0` for 24h. It may be normal overnight/low-volume traffic, so it warrants investigation rather than paging.

These counters do not provide latency, request volume by status, saturation, dependency health, or user/network reachability. Add a histogram such as `invoicesvc_request_duration_seconds` first, with method/route/status labels and bounded cardinality.

## Q10 — personal incident

During production support, we faced an issue where an application was returning intermittent 502 Bad Gateway errors. Initially, I suspected an Nginx configuration issue, so I checked the reverse-proxy configuration and restarted the service, but the issue persisted. I then checked Nginx error logs using tail -f /var/log/nginx/error.log and monitored server resources using top and free -m. This helped identify that the upstream application was becoming unresponsive due to resource utilization. I investigated the application process, optimized the configuration, and restarted the affected service. After confirming that the application was responding correctly, I monitored response times and error rates. To prevent recurrence, I improved application health checks, configured monitoring and alerts, reviewed resource limits, and documented the troubleshooting steps for future incidents.

# Check Nginx errors
tail -f /var/log/nginx/error.log

# Check application processes and resources
top
free -m

# Check application service
systemctl status nginx

# Check listening ports
ss -tulnp

# Test upstream application
curl -I http://127.0.0.1:3000

# Check recent service logs
journalctl -u <application-service> -n 100
