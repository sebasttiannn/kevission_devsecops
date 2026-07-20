resource "azurerm_resource_group" "main" {
  name     = "${var.project_name}-rg"
  location = var.location
}

resource "azurerm_storage_account" "main" {
  name                     = var.storage_account_name # debe ser unico globalmente, solo minusculas/numeros
  resource_group_name      = azurerm_resource_group.main.name
  location                 = azurerm_resource_group.main.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_storage_container" "prendas" {
  name                  = "kevission-prendas"
  storage_account_name = azurerm_storage_account.main.name
  container_access_type = "blob" # lectura publica de las imagenes (solo lectura, no listado)
}
