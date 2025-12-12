from pathlib import Path

import yaml

from testops_copilot.copilot import TestOpsCopilot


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
