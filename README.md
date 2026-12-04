# How Our GitHub Actions Ephemeral Runner Autoscaler Works

### The idea

Imagine a GitHub Actions workflow gets triggered, but our permanent self-hosted runner is already busy or offline. Instead of waiting for runner capacity, what if we could automatically create a temporary runner whenever additional capacity is needed?

That's exactly what this POC demonstrates.

### What happens behind the scenes?

We built a Python-based autoscaler that runs on our Azure VM and communicates with GitHub using its REST APIs.

Here's how the process works:

1. **Check GitHub:** The autoscaler periodically checks the repository for queued jobs and retrieves the status of registered runners.

2. **Identify the requirement:** It checks whether an online, idle runner with the required labels is available. If not, it identifies the need for additional capacity.

3. **Generate a registration token:** Using the GitHub API and our configured Personal Access Token (PAT), it generates a temporary runner registration token.

4. **Create a Docker container:** The Docker Manager launches a new container using our containerized GitHub runner image. It passes the runner name, GitHub URL, registration token, and labels as environment variables.

5. **Execute the job:** The container starts the GitHub Actions runner, registers it with the repository, and waits for GitHub to assign a compatible job.

6. **Clean up automatically:** Once the job completes, the ephemeral runner deregisters itself and exits. Docker's `auto_remove=True` setting automatically removes the container.

### How did we implement it?

We divided the implementation into three main parts:

- **GitHub API integration (`github_api.py`):** Handles queued-job retrieval, runner-status checks, and registration-token generation.
- **Docker Manager (`docker_manager.py`):** Handles creation and management of temporary runner containers.
- **Autoscaler (`autoscaler.py`):** Coordinates the entire process by checking workload demand, calculating available capacity, and requesting new runners when required.

The runner itself is configured through an `entrypoint.sh` script, which registers it using GitHub's `config.sh --ephemeral` option and starts the runner using `run.sh`.

### Commands used to run the POC

Start the autoscaler from the project directory:

```bash
sudo /home/azureuser/github-runner-ephemeral-poc/venv/bin/python autoscaler.py
```

Check running containers:

```bash
sudo docker ps
```

View runner logs while the container is running:

```bash
sudo docker logs -f <container-name>
```

Check all containers, including stopped ones:

```bash
sudo docker ps -a
```

### What we achieved

We successfully tested the complete lifecycle:

**Queued Job → Autoscaler Detection → Docker Container Creation → Runner Registration → Job Execution → Automatic Deregistration → Container Removal**

The POC demonstrates that we can provision GitHub Actions runners dynamically instead of maintaining every additional runner as a permanently running container.

*Current implementation: Single Azure VM, configurable polling interval (120 seconds), and configurable maximum ephemeral runner count.*