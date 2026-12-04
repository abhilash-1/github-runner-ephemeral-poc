
import os
import time
import uuid

from dotenv import load_dotenv

from github_api import GitHubAPI
from docker_manager import DockerManager


def get_runner_labels(runner):
    """Return a runner's labels as lowercase strings."""
    return {
        label["name"].lower()
        for label in runner.get("labels", [])
    }


def get_queued_jobs_without_capacity(queued_jobs, runners):
    """
    Match queued jobs against online, idle runners.

    Each idle runner can accept one job at a time.
    """
    available_runners = [
        get_runner_labels(runner)
        for runner in runners
        if runner.get("status") == "online"
        and not runner.get("busy", False)
    ]

    unmatched_jobs = []

    for job in queued_jobs:
        required_labels = {
            label.lower()
            for label in job.get("labels", [])
        }

        matching_index = next(
            (
                index
                for index, runner_labels in enumerate(available_runners)
                if required_labels.issubset(runner_labels)
            ),
            None
        )

        if matching_index is not None:
            # Reserve this idle runner for this queued job.
            available_runners.pop(matching_index)
        else:
            unmatched_jobs.append(job)

    return unmatched_jobs


def get_ephemeral_containers(docker_manager, prefix):
    """Find active containers created by this autoscaler."""
    containers = docker_manager.client.containers.list(all=True)

    return [
        container
        for container in containers
        if container.name.startswith(prefix)
        and container.status in ("created", "running", "restarting")
    ]


def main():
    load_dotenv()

    github = GitHubAPI()
    docker_manager = DockerManager()

    poll_interval = int(os.getenv("POLL_INTERVAL", "30"))
    max_ephemeral = int(os.getenv("MAX_EPHEMERAL_RUNNERS", "1"))
    runner_prefix = os.getenv(
        "EPHEMERAL_RUNNER_PREFIX",
        "slide1-ephemeral-"
    )

    github_url = (
        f"https://github.com/{github.owner}/{github.repo}"
    )

    print("===================================")
    print(" GitHub Runner Autoscaler")
    print("===================================")
    print(f"Repository: {github.owner}/{github.repo}")
    print(f"Polling interval: {poll_interval} seconds")
    print(f"Maximum ephemeral runners: {max_ephemeral}")
    print(f"Runner name prefix: {runner_prefix}")

    while True:
        try:
            print("\n-----------------------------------")
            print("Checking GitHub runner capacity...")

            queued_jobs = github.get_queued_jobs()
            runners = github.get_registered_runners()

            active_ephemeral = get_ephemeral_containers(
                docker_manager,
                runner_prefix
            )

            registered_names = {
                runner["name"]
                for runner in runners
            }

            # Containers that have started but are not yet
            # visible in GitHub's registered-runner API.
            pending_containers = [
                container
                for container in active_ephemeral
                if container.name not in registered_names
            ]

            unmatched_jobs = get_queued_jobs_without_capacity(
                queued_jobs,
                runners
            )

            print(f"Queued jobs: {len(queued_jobs)}")
            print(f"Registered runners: {len(runners)}")
            print(f"Active ephemeral containers: {len(active_ephemeral)}")
            print(f"Pending runner registrations: {len(pending_containers)}")
            print(f"Jobs without available runners: {len(unmatched_jobs)}")

            for runner in runners:
                print(
                    f"Runner: {runner['name']} | "
                    f"Status: {runner['status']} | "
                    f"Busy: {runner['busy']}"
                )

            if not unmatched_jobs:
                print("No additional runner capacity is required.")

            else:
                required = max(
                    0,
                    len(unmatched_jobs) - len(pending_containers)
                )

                available_slots = max(
                    0,
                    max_ephemeral - len(active_ephemeral)
                )

                runners_to_create = min(
                    required,
                    available_slots
                )

                if runners_to_create == 0:
                    print(
                        "No new runner created. "
                        "Pending runners or the configured maximum "
                        "already provide the available capacity."
                    )

                for _ in range(runners_to_create):
                    runner_name = (
                        f"{runner_prefix}"
                        f"{time.strftime('%Y%m%d%H%M%S')}-"
                        f"{uuid.uuid4().hex[:6]}"
                    )

                    print(f"Creating ephemeral runner: {runner_name}")

                    token_data = github.create_registration_token()

                    docker_manager.create_runner(
                        github_url=github_url,
                        runner_token=token_data["token"],
                        runner_name=runner_name
                    )

                    print(f"Runner creation requested: {runner_name}")

        except Exception as error:
            print(f"Autoscaler cycle failed: {error}")

        print(f"\nNext check in {poll_interval} seconds...")
        time.sleep(poll_interval)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAutoscaler stopped by user.")
