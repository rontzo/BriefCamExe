output "resource_group_name" {
  value = azurerm_resource_group.this.name
}

output "container_group_name" {
  value = azurerm_container_group.tests.name
}

output "logs_command" {
  description = "Shows the test output after the run."
  value       = "az container logs -g ${azurerm_resource_group.this.name} -n ${azurerm_container_group.tests.name}"
}

output "tags" {
  value = local.tags
}
