# 'import os
# import time

# from dotenv import load_dotenv

# from github_api import GitHubAPI
# from docker_manager import DockerManager


# def main():

#     load_dotenv()

#     github = GitHubAPI()
#     docker_manager = DockerManager()

#     poll_interval = int(
#         os.getenv("POLL_INTERVAL", "30")
#     )

#     print("===================================")
#     print(" GitHub Runner Autoscaler")
#     print("===================================")

#     print(f"Repository: {github.owner}/{github.repo}")
#     print(f"Polling interval: {poll_interval} seconds")

#     while True:

#         try:

#             print("\nChecking GitHub workflow activity...")

#             queued_jobs = github.get_queued_jobs()

#             runners = github.get_registered_runners()

#             print(f"\nRegistered runners: {len(runners)}")

#             for runner in runners:
#                 print(
#                     f"- {runner['name']} | "
#                     f"Status: {runner['status']} | "
#                     f"Busy: {runner['busy']}"
#                 )

#             print(f"\nQueued jobs: {len(queued_jobs)}")

#             ephemeral_runners = [
#                 runner
#                 for runner in runners
#                 if runner["name"].startswith("runner-")
#             ]

#             if queued_jobs and len(ephemeral_runners) == 0:

#                 print(
#                     "\nQueued jobs detected."
#                 )

#                 token_data = (
#                     github.create_registration_token()
#                 )

#                 print("\nRegistration Token Created")
#                 print(f"Expires: {token_data['expires_at']}")
#                 print(f"Token: {token_data['token']}")

#                 runner_name = (
#                     f"runner-{int(time.time())}"
#                 )


#                 docker_manager.create_runner(
#                     github_url=(
#                         f"https://github.com/"
#                         f"{github.owner}/"
#                         f"{github.repo}"
#                     ),
#                     runner_token=token_data["token"],
#                     runner_name=runner_name
#                 )

#                 print(
#                     f"Created temporary runner: "
#                     f"{runner_name}"
#                 )

#             elif queued_jobs:

#                 print(
#                     "\nEphemeral runner already "
#                     "exists."
#                 )

#             else:

#                 print(
#                     "\nNo queued jobs currently."
#                 )

#             print(
#                 "\nAutoscaler monitoring "
#                 "cycle completed."
#             )

#         except Exception as error:

#             print(
#                 f"\nError communicating "
#                 f"with GitHub: {error}"
#             )

#         time.sleep(poll_interval)


# if __name__ == "__main__":

#     try:
#         main()

#     except KeyboardInterrupt:
#         print("\nAutoscaler stopped.")'

from dotenv import load_dotenv
from datetime import datetime, timezone

from github_api import GitHubAPI
from docker_manager import DockerManager


def main():

    load_dotenv()

    github = GitHubAPI()
    docker_manager = DockerManager()

    print("===================================")
    print(" GitHub Runner Autoscaler Test")
    print("===================================")

    print(
        f"Repository: "
        f"{github.owner}/{github.repo}"
    )

    print("\nCreating registration token...")

    token_data = github.create_registration_token()

    runner_name = (
    "slide1-ephemeral-"
    + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
)

    print(
        f"Token expires at: "
        f"{token_data['expires_at']}"
    )

    print(
        f"\nCreating runner: "
        f"{runner_name}"
    )

    # docker_manager.create_runner(
    #     github_url=(
    #         f"https://github.com/"
    #         f"{github.owner}/"
    #         f"{github.repo}"
    #     ),
    #     runner_token=token_data["token"],
    #     runner_name=runner_name
    # )

    docker_manager.create_runner(
        github_url=(
            f"https://github.com/"
            f"{github.owner}/"
            f"{github.repo}"
        ),
        runner_token=token_data["token"],
        runner_name=runner_name,
        runner_labels="ephemeral-test"
    )

    print(
        "\nRunner creation request completed."
    )


if __name__ == "__main__":
    main()