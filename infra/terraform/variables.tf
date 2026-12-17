variable "environment_name" {
  description = "Unique name of this temporary environment, e.g. pr-42 or run-1234. Used in every resource name."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9-]{1,20}$", var.environment_name))
    error_message = "Use 1-20 characters: lowercase letters, digits and '-'."
  }
}

variable "name_prefix" {
  description = "Prefix for all resource names."
  type        = string
  default     = "briefcam-tests"
}

variable "location" {
  description = "Azure region."
  type        = string
  default     = "westeurope"
}

variable "container_image" {
  description = "Test-runner image to run, e.g. myregistry.azurecr.io/briefcam-tests:<commit-sha>."
  type        = string
}

variable "registry_server" {
  description = "Private registry host (empty = public image, no login)."
  type        = string
  default     = ""
}

variable "registry_username" {
  description = "Registry user name (only with registry_server)."
  type        = string
  default     = ""
}

variable "registry_password" {
  description = "Registry password or token (only with registry_server)."
  type        = string
  default     = ""
  sensitive   = true
}

variable "pytest_args" {
  description = "Arguments passed to pytest (the image's ENTRYPOINT), e.g. [\"-m\", \"api\"]."
  type        = list(string)
  default     = ["-v"]
}

variable "test_env" {
  description = "Extra environment variables for the tests (see infra/docker/.env.example)."
  type        = map(string)
  default     = {}
}

variable "cpu" {
  description = "CPU cores for the container."
  type        = number
  default     = 1
}

variable "memory_gb" {
  description = "Memory in GB for the container (Chromium needs about 2)."
  type        = number
  default     = 2
}

# --- Tags ---
variable "owner" {
  description = "Person or team responsible for the resources."
  type        = string
}

variable "purpose" {
  description = "Why the environment exists."
  type        = string
  default     = "automated-tests"
}

variable "ttl_hours" {
  description = "Hours after creation when the environment may be deleted by a cleanup job."
  type        = number
  default     = 4
}

variable "pipeline_run_id" {
  description = "CI run that created the environment, e.g. GitHub's run id (\"local\" when run by hand)."
  type        = string
  default     = "local"
}
