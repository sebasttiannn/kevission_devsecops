module "networking" {
  source = "../../modules/networking"

  project_name          = var.project_name
  azs                   = var.azs
  public_subnet_cidrs   = var.public_subnet_cidrs
  private_subnet_cidrs  = var.private_subnet_cidrs
}

module "security" {
  source = "../../modules/security"

  project_name = var.project_name
  vpc_id       = module.networking.vpc_id
  app_port     = var.app_port
  admin_cidr   = var.admin_cidr
}

module "database" {
  source = "../../modules/database"

  project_name          = var.project_name
  db_username           = var.db_username
  db_password           = var.db_password
  db_subnet_group_name  = module.networking.db_subnet_group_name
  db_sg_id              = module.security.db_sg_id
  multi_az              = var.db_multi_az
}

module "storage_azure" {
  source = "../../modules/storage_azure"

  project_name          = var.project_name
  location              = var.azure_location
  storage_account_name  = var.azure_storage_account_name
}

module "loadbalancer" {
  source = "../../modules/loadbalancer"

  project_name      = var.project_name
  vpc_id            = module.networking.vpc_id
  alb_sg_id         = module.security.alb_sg_id
  public_subnet_ids = module.networking.public_subnet_ids
  app_port          = var.app_port
}

module "compute" {
  source = "../../modules/compute"

  project_name      = var.project_name
  instance_type     = var.instance_type
  key_name          = var.key_name
  app_sg_id         = module.security.app_sg_id
  subnet_ids        = module.networking.public_subnet_ids
  target_group_arn  = module.loadbalancer.target_group_arn
  desired_capacity  = var.desired_capacity
  min_size          = var.min_size
  max_size          = var.max_size

  repo_url    = var.repo_url
  repo_branch = var.repo_branch

  db_endpoint = module.database.endpoint
  db_name     = var.db_name
  db_username = var.db_username
  db_password = var.db_password

  storage_type    = "azure"
  azure_conn_str  = module.storage_azure.connection_string
  azure_container = module.storage_azure.container_name

  openweather_key = var.openweather_key
  secret_key      = var.flask_secret_key
  app_port        = var.app_port
}
