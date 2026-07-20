output "app_url" {
  description = "URL publica de la aplicacion (dale un par de minutos tras el apply para que el ASG bootstrapee)"
  value       = "http://${module.loadbalancer.alb_dns_name}"
}

output "rds_endpoint" {
  value = module.database.endpoint
}

output "asg_name" {
  value = module.compute.asg_name
}
