variable "project_name" { type = string }
variable "location" {
  type    = string
  default = "Brazil South"
}
variable "storage_account_name" {
  description = "Nombre unico global, 3-24 caracteres, solo minusculas y numeros, ej kevissionstorage01"
  type        = string
}
