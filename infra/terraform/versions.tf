terraform {
  required_version = ">= 1.6"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    time = {
      source  = "hashicorp/time"
      version = "~> 0.12"
    }
  }

  # Remote state in an Azure Storage blob (shared by the team, locked during apply).
  # Values are given at init time, one state file (key) per environment:
  #   terraform init -backend-config=backend.hcl -backend-config="key=<environment_name>.tfstate"
  backend "azurerm" {}
}

provider "azurerm" {
  features {}
  # Subscription and credentials come from the environment (ARM_SUBSCRIPTION_ID, ARM_CLIENT_ID, ...)
  # or from `az login` - nothing secret is stored here.
}
