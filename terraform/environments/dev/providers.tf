terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }

  # Recomendado: backend remoto para trabajo en equipo (S3 + DynamoDB lock).
  # Descomenta y ajusta una vez creado el bucket, o dejalo local para la PoC.
  # backend "s3" {
  #   bucket         = "kevission-terraform-state"
  #   key            = "dev/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "kevission-terraform-locks"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.aws_region
}

provider "azurerm" {
  features {}
  resource_provider_registrations = "none"
}
