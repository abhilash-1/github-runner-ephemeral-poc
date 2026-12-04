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

        print(f"Creating container {runner_name}")

        self.client.containers.run(
            image="containerized-github-runner:latest",
            name=runner_name,
            detach=True,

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
