# Example values. In CI these are passed with -var, e.g. -var="pipeline_run_id=${{ github.run_id }}".
environment_name = "run-1234"
owner            = "qa-team"
container_image  = "myregistry.azurecr.io/briefcam-tests:abc1234"
registry_server  = "myregistry.azurecr.io"
pytest_args      = ["-v", "-m", "api"]
ttl_hours        = 4
pipeline_run_id  = "1234"
test_env = {
  LOG_LEVEL = "INFO"
}
