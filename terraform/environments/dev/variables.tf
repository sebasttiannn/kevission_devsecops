variable "project_name" {
  type    = string
  default = "kevission"
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "azs" {
  description = "Minimo 2 AZ para cumplir alta disponibilidad"
  type        = list(string)
  default     = ["us-east-1a", "us-east-1b"]
}

variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.0.11.0/24", "10.0.12.0/24"]
}

variable "app_port" {
  type    = number
  default = 5000
}

variable "admin_cidr" {
  description = "Tu IP publica actual + /32. Consultala en whatismyip.com antes de aplicar."
  type        = string
}

variable "instance_type" {
  type    = string
  default = "t3.micro"
}

variable "key_name" {
  description = "Key pair EC2 ya creado en la consola (solo para SSH de emergencia, no para desplegar)"
  type        = string
}

variable "desired_capacity" {
  type    = number
  default = 2
}
variable "min_size" {
  type    = number
  default = 2
}
variable "max_size" {
  type    = number
  default = 4
}

variable "repo_url" {
  description = "URL publica (o con token) del repo Git donde vive esta app"
  type        = string
}
variable "repo_branch" {
  type    = string
  default = "main"
}

variable "db_name" {
  type    = string
  default = "kevission"
}
variable "db_username" {
  type    = string
  default = "kevission_admin"
}
variable "db_password" {
  type      = string
  sensitive = true
}
variable "db_multi_az" {
  type    = bool
  default = false
}

variable "azure_location" {
  type    = string
  default = "Brazil South"
}
variable "azure_storage_account_name" {
  description = "Debe ser unico a nivel global en Azure"
  type        = string
}

variable "openweather_key" {
  type    = string
  default = ""
}
variable "flask_secret_key" {
  type      = string
  sensitive = true
}
