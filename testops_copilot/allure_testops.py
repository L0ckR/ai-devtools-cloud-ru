"""Simple Allure TestOps integration for importing generated cases."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable

import requests


@dataclass
class AllureTestOpsClient:
    """Push rendered tests into Allure TestOps via REST API."""

    base_url: str
    project_id: str
    token: str

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": f"Api-Token {self.token}"}

    def import_cases(self, files: Iterable[str]) -> requests.Response:
        """Import python test files as Allure TestOps cases."""

        url = f"{self.base_url}/api/rs/import/{self.project_id}"
        multipart_files = [("files", (f"test_{idx}.py", content, "text/x-python")) for idx, content in enumerate(files)]

        response = requests.post(url, headers=self._headers(), files=multipart_files, timeout=30)
        response.raise_for_status()
        return response

    def sync_launch(self, launch_name: str, testplan_id: str) -> requests.Response:
        """Trigger a launch synchronization inside Allure TestOps."""

        url = f"{self.base_url}/api/rs/launch/{self.project_id}/sync"
        payload: Dict[str, str] = {"launchName": launch_name, "testPlanId": testplan_id}

        response = requests.post(url, headers=self._headers(), json=payload, timeout=30)
        response.raise_for_status()
        return response
