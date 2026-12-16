locals {
  name = "${var.name_prefix}-${var.environment_name}"

  # time_static keeps the creation time fixed after the first apply (timestamp() would change on every plan).
  tags = {
    owner           = var.owner
    purpose         = var.purpose
    environment     = var.environment_name
    created_at      = time_static.created.rfc3339
    ttl_hours       = tostring(var.ttl_hours)
    expires_at      = timeadd(time_static.created.rfc3339, "${var.ttl_hours}h")
    pipeline_run_id = var.pipeline_run_id
    managed_by      = "terraform"
  }
}

resource "time_static" "created" {}

resource "azurerm_resource_group" "this" {
  name     = "rg-${local.name}"
  location = var.location
  tags     = local.tags
}

# Azure Container Instances: runs the test container once and stops (restart_policy = "Never").
resource "azurerm_container_group" "tests" {
  name                = "aci-${local.name}"
  resource_group_name = azurerm_resource_group.this.name
  location            = azurerm_resource_group.this.location
  os_type             = "Linux"
  restart_policy      = "Never"
  ip_address_type     = "None" # outbound only; the tests call public sites, nothing calls in
  tags                = local.tags

  dynamic "image_registry_credential" {
    for_each = var.registry_server == "" ? [] : [1]
    content {
      server   = var.registry_server
      username = var.registry_username
      password = var.registry_password
    }
  }

  container {
    name   = "tests"
    image  = var.container_image
    cpu    = var.cpu
    memory = var.memory_gb

    # Same as `docker run IMAGE <pytest args>`: the image ENTRYPOINT is python -m pytest.
    commands = concat(["python", "-m", "pytest", "-p", "no:cacheprovider"], var.pytest_args)

    environment_variables = var.test_env
  }
}
