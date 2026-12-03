
import os
from urllib import response
import requests


class GitHubAPI:

    def __init__(self):
        self.owner = os.getenv("GITHUB_OWNER")
        self.repo = os.getenv("GITHUB_REPO")

        token = os.getenv("GITHUB_PAT")

        if not token:
            raise ValueError("GITHUB_PAT is missing")

        if not self.owner or not self.repo:
            raise ValueError("GitHub owner or repository is missing")

        self.base_url = (
            f"https://api.github.com/repos/{self.owner}/{self.repo}"
        )

        self.headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28"
        }

    def create_registration_token(self):
        url = (
            f"{self.base_url}/actions/runners/registration-token"
        )

        response = requests.post(
            url,
            headers=self.headers,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    def _get(self, endpoint):
        url = f"{self.base_url}/{endpoint}"

        response = requests.get(
            url,
            headers=self.headers,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    def get_workflow_runs(self):
        data = self._get("actions/runs?per_page=20")
        return data.get("workflow_runs", [])

    def get_jobs(self, run_id):
        data = self._get(
            f"actions/runs/{run_id}/jobs?per_page=100"
        )
        return data.get("jobs", [])

    def get_queued_jobs(self):

        queued_jobs = []

        workflow_runs = self.get_workflow_runs()

        for run in workflow_runs:

            if run.get("status") == "completed":
                continue

            run_id = run["id"]

            jobs = self.get_jobs(run_id)

            for job in jobs:

                if job.get("status") == "queued":

                    queued_jobs.append({
                        "job_id": job["id"],
                        "job_name": job["name"],
                        "run_id": run_id,
                        "workflow_name": run["name"],
                        "labels": job.get("labels", [])
                    })

        return queued_jobs

    def get_registered_runners(self):

        data = self._get("actions/runners")

        return data.get("runners", [])
