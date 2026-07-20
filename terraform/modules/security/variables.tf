variable "project_name" {
  type = string
}

variable "vpc_id" {
  type = string
}

variable "app_port" {
  type    = number
  default = 5000
}

variable "admin_cidr" {
  description = "IP publica del/los administradores en formato CIDR, ej 190.12.34.56/32. NUNCA dejar 0.0.0.0/0 aqui."
  type        = string
}
