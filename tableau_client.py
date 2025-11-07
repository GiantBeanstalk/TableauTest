import httpx
from typing import Optional


class TableauClient:
    """Client for interacting with Tableau REST API using Personal Access Token"""

    def __init__(self, server_url: str, site_id: str = ""):
        """
        Initialize Tableau client

        Args:
            server_url: Tableau Server URL (e.g., "https://tableau.example.com")
            site_id: Site ID (content URL). Use empty string for default site.
        """
        self.server_url = server_url.rstrip("/")
        self.site_id = site_id
        self.api_version = "3.21"  # Tableau API version
        self.base_url = f"{self.server_url}/api/{self.api_version}"
        self.auth_token: Optional[str] = None
        self.site_uuid: Optional[str] = None

    def sign_in(self, token_name: str, token_value: str) -> None:
        """
        Sign in to Tableau Server using Personal Access Token

        Args:
            token_name: PAT token name
            token_value: PAT token secret
        """
        url = f"{self.base_url}/auth/signin"

        payload = {
            "credentials": {
                "personalAccessTokenName": token_name,
                "personalAccessTokenSecret": token_value,
                "site": {
                    "contentUrl": self.site_id
                }
            }
        }

        with httpx.Client() as client:
            response = client.post(url, json=payload)
            response.raise_for_status()

            data = response.json()
            self.auth_token = data["credentials"]["token"]
            self.site_uuid = data["credentials"]["site"]["id"]

        print(f"Successfully signed in to site: {self.site_uuid}")

    def refresh_workbook(self, workbook_id: str) -> dict:
        """
        Refresh a workbook's extracts

        Args:
            workbook_id: The ID of the workbook to refresh

        Returns:
            Job information dict
        """
        if not self.auth_token or not self.site_uuid:
            raise RuntimeError("Must sign in before refreshing workbook")

        url = f"{self.base_url}/sites/{self.site_uuid}/workbooks/{workbook_id}/refresh"

        headers = {
            "X-Tableau-Auth": self.auth_token,
            "Content-Type": "application/json"
        }

        with httpx.Client() as client:
            response = client.post(url, headers=headers)
            response.raise_for_status()

            data = response.json()
            job = data.get("job", {})

        print(f"Refresh job created: {job.get('id')}")
        return job

    def get_job_status(self, job_id: str) -> dict:
        """
        Check the status of a refresh job

        Args:
            job_id: The job ID to check

        Returns:
            Job status dict
        """
        if not self.auth_token or not self.site_uuid:
            raise RuntimeError("Must sign in before checking job status")

        url = f"{self.base_url}/sites/{self.site_uuid}/jobs/{job_id}"

        headers = {
            "X-Tableau-Auth": self.auth_token
        }

        with httpx.Client() as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()

            data = response.json()
            job = data.get("job", {})

        return job

    def sign_out(self) -> None:
        """Sign out from Tableau Server"""
        if not self.auth_token:
            return

        url = f"{self.base_url}/auth/signout"

        headers = {
            "X-Tableau-Auth": self.auth_token
        }

        with httpx.Client() as client:
            response = client.post(url, headers=headers)
            response.raise_for_status()

        print("Successfully signed out")
        self.auth_token = None
        self.site_uuid = None
