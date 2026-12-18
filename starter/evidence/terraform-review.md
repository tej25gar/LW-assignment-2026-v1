# Q7 review

| Problem | Risk | Fix |
|---|---|---|
| Static mock AWS credentials in provider | Encourages committed credentials and masks real authentication | Provider uses ambient/OIDC credentials only |
| Unbounded, unencrypted backup bucket | Uncontrolled cost and data exposure | Public access block, SSE, versioning, 90-day lifecycle and old-version expiry |
| `s3:*` on `*` | Backup user can alter any S3 resource | Bucket-scoped ListBucket and object Get/Put only |
| App SG exposed SSH; DB exposed Postgres to internet | Remote compromise/data breach | ALB→app and app→DB SG references only; no SSH rule |
| Undefined `web` SG | Validation failure | Defined ALB SG |
| Public, unencrypted RDS with inline password and no recovery controls | Public database, secret leak, destructive loss | Private/encrypted RDS, Secrets Manager-managed password, backups, deletion protection and final snapshot |
| Fixed 24-hour DNS CNAME | Slow migration/rollback | 60-second weighted Route 53 record with configurable weight |
| db.t3.medium and fixed 50 GB | Unnecessary baseline cost for a small non-HA environment | t4g.micro default, gp3 20 GB with autoscaling cap; multi-AZ configurable for production |

For a team, use an encrypted versioned S3 remote state bucket, DynamoDB locking (or Terraform Cloud), least-privilege CI role, and separate state per environment. In CI run `terraform fmt -check -recursive`, `terraform init -backend=false`, `terraform validate`, `tflint`, and `tfsec` (or Trivy config).
