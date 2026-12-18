variable "region" { type = string }
variable "vpc_id" { type = string }
variable "db_subnet_ids" { type = list(string) }
variable "zone_id" { type = string }
variable "alb_dns_name" { type = string }
variable "backup_bucket_name" { type = string }
variable "app_fqdn" { type = string }
variable "cloudflare_ipv4_cidrs" { type = list(string) }
variable "migration_weight" { type = number }
variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
variable "db_multi_az" {
  type    = bool
  default = false
}
