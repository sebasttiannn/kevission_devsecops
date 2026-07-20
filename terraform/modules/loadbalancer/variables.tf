variable "project_name" { type = string }
variable "vpc_id" { type = string }
variable "alb_sg_id" { type = string }
variable "public_subnet_ids" {
  type = list(string)
}
variable "app_port" {
  type    = number
  default = 5000
}
