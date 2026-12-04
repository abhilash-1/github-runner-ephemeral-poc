# GitHub Actions Ephemeral Runner Autoscaler – POC Documentation

## 1. Overview

The GitHub Actions Ephemeral Runner Autoscaler is designed to dynamically create temporary, containerized GitHub Actions runners based on workload demand.

Instead of depending entirely on permanently running self-hosted runners, the autoscaler monitors GitHub Actions job queues and available runner capacity. When queued jobs cannot be handled by available compatible runners, it creates temporary runner containers to handle the additional workload.

Each ephemeral runner is designed to execute a single job and then automatically deregister and terminate.

## 2. Architecture Components

The POC consists of the following components:

- **Azure Virtual Machine:** Hosts Docker and runs the autoscaler application.
- **Autoscaler (Python):** Periodically checks GitHub for queued jobs and available runner capacity.
- **GitHub API Integration:** Retrieves queued job information, registered runner status, and generates runner registration tokens.
- **Docker Manager:** Creates and manages ephemeral runner containers.
- **Containerized GitHub Runner:** Registers with GitHub, receives an assigned job, executes it, and exits after completion.
- **GitHub Actions Workflow:** Defines the jobs and runner labels required for execution.

## 3. How the Autoscaler Works

The autoscaler operates through a continuous polling mechanism.

1. **Polling GitHub:** The Python autoscaler checks GitHub periodically based on the configured polling interval (currently 120 seconds).

2. **Checking Job Queue:** It retrieves queued jobs from the configured GitHub repository.

3. **Checking Runner Availability:** It retrieves registered runners and checks their online/offline status, busy/idle status, and labels.

4. **Identifying Capacity Requirements:** It identifies queued jobs that do not have a compatible online and idle runner available.

5. **Creating an Ephemeral Runner:** If additional capacity is required and the configured maximum runner limit allows it, the autoscaler generates a runner registration token through the GitHub API.

6. **Launching the Container:** The Docker Manager creates a new container using the containerized runner image and passes the required GitHub configuration, registration token, runner name, and labels.

7. **Job Execution:** The temporary runner registers with GitHub and listens for jobs. GitHub assigns a compatible queued job to the runner.

8. **Automatic Cleanup:** Once the job completes, the ephemeral runner deregisters itself and exits. Docker's `auto_remove` option automatically removes the container after its process exits.

## 4. Runner Lifecycle

The ephemeral runner follows this lifecycle:

**Queued Job → Capacity Check → Runner Creation → GitHub Registration → Job Execution → Runner Deregistration → Container Removal**

The runner is configured using GitHub's `--ephemeral` registration option, which allows it to accept only one job before terminating.

## 5. Configuration Parameters

The autoscaler supports configurable parameters through environment variables in the `.env` file.

| Parameter | Purpose |
|---|---|
| `POLL_INTERVAL` | Defines how frequently the autoscaler checks GitHub (currently 120 seconds). |
| `MAX_EPHEMERAL_RUNNERS` | Defines the maximum number of active ephemeral runners allowed. |
| `EPHEMERAL_RUNNER_PREFIX` | Defines the naming prefix used for temporary runner containers. |

These settings allow the polling frequency, runner capacity, and naming convention to be adjusted without changing the core autoscaler logic.

## 6. Resource Management

Each ephemeral runner container is configured with resource limits to avoid consuming excessive VM resources.

Current container configuration:

- Memory limit: 1 GB
- CPU limit: 0.5 CPU
- Docker socket mounted into the runner container to allow Docker operations through the host Docker daemon.
- Automatic container removal after the runner process exits.

## 7. POC Validation

The following functionality has been implemented and tested:

- GitHub API integration for retrieving queued jobs and registered runners.
- Detection of queued jobs without available compatible runner capacity.
- Dynamic creation of temporary runner containers.
- Successful runner registration with GitHub.
- Successful execution of a GitHub Actions job on an ephemeral runner.
- Automatic deregistration after job completion.
- Automatic removal of the completed runner container.

The POC successfully demonstrates the complete ephemeral runner lifecycle.

## 8. Current Scope and Future Enhancements

The current implementation demonstrates queue-based ephemeral runner provisioning on a single Azure VM.

Potential future enhancements include:

- Running the autoscaler as a background service using systemd.
- Centralized runner and container logging.
- Improved error handling and recovery for failed runner provisioning.
- Advanced autoscaling and resource-aware capacity management.
- Supporting multiple repositories and different application workloads.

## 9. Conclusion

The POC demonstrates how GitHub Actions self-hosted runner infrastructure can dynamically provision temporary containerized runners based on queued workload demand.

This approach reduces the need to keep additional runners running continuously and provides a foundation for a more scalable, resource-managed GitHub Actions runner framework.