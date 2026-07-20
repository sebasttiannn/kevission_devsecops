variable "project_name" { type = string }
variable "instance_type" {
  type    = string
  default = "t3.micro"
}
variable "key_name" {
  description = "Nombre del key pair EC2 existente (para SSH de emergencia)"
  type        = string
}
variable "app_sg_id" { type = string }
variable "subnet_ids" {
  description = "Subredes (una por AZ) donde se distribuiran las instancias del ASG"
  type        = list(string)
}
variable "target_group_arn" { type = string }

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

variable "repo_url" { type = string }
variable "repo_branch" {
  type    = string
  default = "main"
}

variable "db_endpoint" { type = string }
variable "db_name" { type = string }
variable "db_username" { type = string }
variable "db_password" {
  type      = string
  sensitive = true
}

variable "storage_type" {
  type    = string
  default = "azure"
}
variable "azure_conn_str" {
  type      = string
  sensitive = true
  default   = ""
}
variable "azure_container" {
  type    = string
  default = "kevission-prendas"
}

variable "openweather_key" {
  type    = string
  default = ""
}
variable "secret_key" {
  type      = string
  sensitive = true
}
variable "app_port" {
  type    = number
  default = 5000
}
