"""Utilities for exporting generated test cases via GitLab API."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import requests


@dataclass
class GitLabExporter:
    """Commit files to GitLab repositories using the v4 API."""

    base_url: str
    project_id: str
    private_token: str

    def _headers(self) -> Dict[str, str]:
        return {"PRIVATE-TOKEN": self.private_token}

    def commit_file(
        self,
        branch: str,
        file_path: str,
        content: str,
        commit_message: str,
    ) -> requests.Response:
        """Create a commit that adds or updates a file."""

        url = f"{self.base_url}/api/v4/projects/{self.project_id}/repository/commits"
        actions: List[Dict[str, str]] = [
            {
                "action": "upsert",
                "file_path": file_path,
                "content": content,
            }
        ]

        payload = {
            "branch": branch,
            "commit_message": commit_message,
            "actions": actions,
        }

        response = requests.post(url, headers=self._headers(), json=payload, timeout=30)
        response.raise_for_status()
        return response
