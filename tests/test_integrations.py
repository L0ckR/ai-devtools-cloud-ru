from types import SimpleNamespace

import pytest

from testops_copilot.allure_testops import AllureTestOpsClient
from testops_copilot.gitlab_export import GitLabExporter


class DummyResponse(SimpleNamespace):
    def raise_for_status(self):
        return None


@pytest.fixture
def dummy_post(monkeypatch):
    calls = []

    def fake_post(*args, **kwargs):
        calls.append({"args": args, "kwargs": kwargs})
        return DummyResponse(status_code=200)

    monkeypatch.setattr("requests.post", fake_post)
    return calls


def test_gitlab_export_uses_expected_payload(dummy_post):
    exporter = GitLabExporter(base_url="https://gitlab.example.com", project_id="123", private_token="token")

    exporter.commit_file(
        branch="main",
        file_path="tests/test_example.py",
        content="print('hello')",
        commit_message="Add test",
    )

    call = dummy_post[0]
    assert call["args"][0] == "https://gitlab.example.com/api/v4/projects/123/repository/commits"
    assert call["kwargs"]["json"]["branch"] == "main"
    assert call["kwargs"]["headers"] == {"PRIVATE-TOKEN": "token"}


def test_allure_import_builds_files_payload(dummy_post):
    client = AllureTestOpsClient(base_url="https://allure.example.com", project_id="42", token="api-token")

    client.import_cases(["print('case')"])  # type: ignore[arg-type]

    call = dummy_post[0]
    assert call["args"][0] == "https://allure.example.com/api/rs/import/42"
    assert call["kwargs"]["headers"] == {"Authorization": "Api-Token api-token"}
    assert call["kwargs"]["files"][0][0] == "files"


def test_allure_sync_launch_payload(dummy_post):
    client = AllureTestOpsClient(base_url="https://allure.example.com", project_id="42", token="api-token")

    client.sync_launch(launch_name="nightly", testplan_id="tp-123")

    call = dummy_post[0]
    assert call["args"][0] == "https://allure.example.com/api/rs/launch/42/sync"
    assert call["kwargs"]["json"] == {"launchName": "nightly", "testPlanId": "tp-123"}
