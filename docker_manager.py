# import docker
# import time


# class DockerManager:

#     def __init__(self):

#         self.client = docker.from_env()

#     def create_runner(
#         self,
#         github_url,
#         runner_token,
#         runner_name
#     ):

#         print(
#             f"Creating runner: "
#             f"{runner_name}"
#         )

#         self.client.containers.run(
#             image="github-runner-ephemeral-poc:latest",

#             name=runner_name,

#             detach=True,

#             remove=False,

#             environment={
#                 "GITHUB_URL": github_url,
#                 "RUNNER_TOKEN": runner_token,
#                 "RUNNER_NAME": runner_name
#             },

#             volumes={
#                 "/var/run/docker.sock": {
#                     "bind": "/var/run/docker.sock",
#                     "mode": "rw"
#                 }
#             }
#         )

#         print(
#             f"Runner container "
#             f"{runner_name} created."
#         )



import docker


class DockerManager:

    def __init__(self):
        self.client = docker.from_env()

    def create_runner(
        self,
        github_url,
        runner_token,
        runner_name,
        runner_labels="ephemeral-test"
    ):

        print(f"Creating ephemeral runner: {runner_name}")

        container = self.client.containers.run(
            image="containerized-github-runner:latest",

            name=runner_name,

            detach=True,

            # Automatically remove the container after it exits
            auto_remove=True,

            # Resource limits for the runner container
            mem_limit="1g",
            nano_cpus=500_000_000,

            # Docker metadata for identifying managed runners
            labels={
                "managed-by": "github-runner-autoscaler",
                "runner-type": "ephemeral",
                "repository": "slide-1"
            },

            environment={
                "GITHUB_URL": github_url,
                "RUNNER_TOKEN": runner_token,
                "RUNNER_NAME": runner_name,
                "RUNNER_LABELS": runner_labels
            },

            volumes={
                "/var/run/docker.sock": {
                    "bind": "/var/run/docker.sock",
                    "mode": "rw"
                }
            }
        )

        print(f"Container created: {runner_name}")
        print(f"Container ID: {container.short_id}")

        return container

    def get_managed_runners(self):

        containers = self.client.containers.list(
            all=True,
            filters={
                "label": "managed-by=github-runner-autoscaler"
            }
        )

        return containers

    def remove_runner(self, runner_name):

        try:
            container = self.client.containers.get(runner_name)

            container.remove(force=True)

            print(f"Removed runner container: {runner_name}")

        except docker.errors.NotFound:

            print(f"Runner container not found: {runner_name}")