from pathlib import Path
from unittest.mock import MagicMock

import yaml

from testops_copilot.copilot import TestOpsCopilot
from testops_copilot.llm_client import LLMClient


def test_ui_prompt_includes_outline_details():
    copilot = TestOpsCopilot()
    scenario = copilot.parse_ui_outline(
        """
        Page: Price calculator landing — hero, navigation
        Action: Open calculator → Page loads
        Catalog: Compute — cards show price/month
        Configuration: Compute cpu=4, ram=8GiB
        Free tier: Compute vcpu=1, ram=1GiB
        """
    )

    prompt = copilot.build_ui_prompt(scenario)

    assert "Price calculator landing" in prompt
    assert "Compute: cards show price/month" in prompt
    assert "Free tier rules" in prompt


def test_api_prompt_lists_resources(tmp_path: Path):
    spec_path: Path = tmp_path / "sample_openapi.yaml"
    spec_path.write_text(
        yaml.safe_dump(
            {
                "openapi": "3.0.0",
                "paths": {
                    "/v3/vms": {
                        "get": {"summary": "List VMs", "tags": ["vms"]},
                        "post": {"summary": "Create VM", "tags": ["vms"]},
                    },
                    "/v3/vms/{id}": {
                        "get": {"summary": "Read VM", "tags": ["vms"]},
                        "delete": {"summary": "Delete VM", "tags": ["vms"]},
                    },
                },
            }
        )
    )

    copilot = TestOpsCopilot()
    normalized = copilot.load_openapi(spec_path)
    prompt = copilot.build_api_prompt(normalized)

    assert "Resource: vms" in prompt
    assert "GET /v3/vms" in prompt
    assert "DELETE /v3/vms/{id}" in prompt


def test_generate_ui_cases_proxies_to_llm():
    llm = MagicMock(spec=LLMClient)
    llm.generate_cases.return_value = "cases"
    copilot = TestOpsCopilot(llm_client=llm)

    result = copilot.generate_ui_cases("prompt", model="custom", temperature=0.2)

    llm.generate_cases.assert_called_once_with(
        prompt="prompt", model="custom", max_tokens=2500, temperature=0.2, top_p=0.95
    )
    assert result == "cases"


def test_embed_requirements_returns_vectors():
    llm = MagicMock(spec=LLMClient)
    llm.embed.return_value = [[0.1, 0.2]]
    copilot = TestOpsCopilot(llm_client=llm)

    vectors = copilot.embed_requirements(["foo"], model="emb")

    llm.embed.assert_called_once_with(texts=["foo"], model="emb")
    assert vectors == [[0.1, 0.2]]
