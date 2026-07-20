variable "project_name" {
  type = string
}

variable "instance_class" {
  type    = string
  default = "db.t3.micro"
}

variable "db_name" {
  type    = string
  default = "kevission"
}

variable "db_username" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "db_subnet_group_name" {
  type = string
}

variable "db_sg_id" {
  type = string
}

variable "multi_az" {
  description = "Activa una replica sincrona en otra AZ (mayor disponibilidad, mayor costo)"
  type        = bool
  default     = false
}
