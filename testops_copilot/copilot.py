"""High-level orchestration helpers for TestOps Copilot.

The :class:`TestOpsCopilot` class stitches together parsing of UI
outlines, OpenAPI normalization and rendering/export of Allure TestOps
as Code templates. It keeps the core flows close to the original
requirements: generate manual cases, derive UI/API automation, and
publish artifacts to GitLab or Allure TestOps.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional, Sequence

from .allure_testops import AllureTestOpsClient
from .case_models import TestCaseTemplate
from .gitlab_export import GitLabExporter
from .openapi_importer import OpenAPINormalized, OpenAPINormalizer
from .llm_client import LLMClient
from .templates import render_test_case
from .ui_parser import UIScenario, UIScenarioParser


@dataclass
class PublishResult:
    """Result of publishing a rendered test case."""

    file_path: str
    content: str
    commit_message: str


class TestOpsCopilot:
    """Coordinate parsing, prompt building and publishing for QA assets."""

    __test__ = False

    def __init__(
        self,
        gitlab_exporter: Optional[GitLabExporter] = None,
        allure_client: Optional[AllureTestOpsClient] = None,
        llm_client: Optional[LLMClient] = None,
    ) -> None:
        self.gitlab_exporter = gitlab_exporter
        self.allure_client = allure_client
        self.llm_client = llm_client
        self.ui_parser = UIScenarioParser()
        self.openapi_normalizer = OpenAPINormalizer()

    def parse_ui_outline(self, outline: str) -> UIScenario:
        """Parse a free-text outline into structured UI entities."""

        return self.ui_parser.parse(outline)

    def load_openapi(self, spec_path: Path) -> OpenAPINormalized:
        """Load and normalize an OpenAPI 3.0 spec for Evolution Compute."""

        return self.openapi_normalizer.load(spec_path)

    def build_ui_prompt(self, scenario: UIScenario) -> str:
        """Create a prompt block for generating UI cases and automation."""

        hints = scenario.to_case_hints()
        lines = [
            "Generate Allure TestOps as Code test cases for Cloud.ru Price Calculator.",
            "Follow Arrange/Act/Assert, add allure.title/severity/epic/feature/story and tags.",
            "Propose Playwright e2e steps for the same cases.",
            "Reflect coverage radar expectations: highlight gaps or duplicates you spot.",
            "",
            "Pages:",
            *[f"- {page}" for page in hints["pages"]],
            "Catalog:",
            *[f"- {item}" for item in hints["catalog"]],
            "Configurations:",
            *[f"- {cfg}" for cfg in hints["configurations"]],
            "Free tier rules:",
            *[f"- {rule}" for rule in hints["free_tier"]],
            "Output: Python snippets with allure decorators + Playwright outline.",
        ]
        return "\n".join(line for line in lines if line.strip())

    def build_api_prompt(
        self,
        spec: OpenAPINormalized,
        resources: Optional[Sequence[str]] = None,
    ) -> str:
        """Create a prompt for API case generation based on normalized spec."""

        selected = resources or list(spec.resources.keys())
        lines = [
            "Generate Allure TestOps as Code and pytest+httpx automation for Evolution Compute.",
            "Authenticate with bearer userPlaneApiToken.",
            "Add CRUD coverage for VMs, Disks and Flavors; avoid duplicates, call out gaps.",
            "",
        ]

        for name in selected:
            resource = spec.resources.get(name)
            if not resource:
                continue
            lines.append(f"Resource: {resource.name}")
            for op in resource.operations:
                parameter_hint = ", ".join(
                    f"{param.name} ({param.location})" for param in op.parameters
                )
                summary = op.summary or op.operation_id or f"{op.method.upper()} {op.path}"
                lines.append(
                    f"- {op.crud.upper()} {op.method.upper()} {op.path}: {summary}"
                    f" | params: {parameter_hint or 'none'}"
                )
            lines.append("")

        lines.append("Return Python code blocks ready for linting and CI.")
        return "\n".join(line for line in lines if line.strip())

    def generate_ui_cases(
        self,
        prompt: str,
        model: str = "ai-sage/GigaChat3-10B-A1.8B",
        max_tokens: int = 2500,
        temperature: float = 0.5,
        top_p: float = 0.95,
    ) -> str:
        """Call LLM to generate UI-focused Allure TestOps cases."""

        if not self.llm_client:
            raise ValueError("LLM client is not configured")
        return self.llm_client.generate_cases(
            prompt=prompt,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

    def generate_api_cases(
        self,
        prompt: str,
        model: str = "ai-sage/GigaChat3-10B-A1.8B",
        max_tokens: int = 2500,
        temperature: float = 0.5,
        top_p: float = 0.95,
    ) -> str:
        """Call LLM to generate API cases and automation snippets."""

        if not self.llm_client:
            raise ValueError("LLM client is not configured")
        return self.llm_client.generate_cases(
            prompt=prompt,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

    def embed_requirements(
        self, requirements: Sequence[str], model: str = "Qwen/Qwen3-Embedding-0.6B"
    ) -> Sequence[Sequence[float]]:
        """Embed requirement texts for coverage or clustering tasks."""

        if not self.llm_client:
            raise ValueError("LLM client is not configured")
        return self.llm_client.embed(texts=requirements, model=model)

    def render_case(self, template: TestCaseTemplate) -> str:
        """Render a test template into executable pytest code."""

        return render_test_case(template)

    def publish_case(
        self,
        template: TestCaseTemplate,
        file_path: str,
        branch: str,
        commit_message: str,
    ) -> PublishResult:
        """Render and commit a case to GitLab in a single call."""

        if not self.gitlab_exporter:
            raise ValueError("GitLab exporter is not configured")

        content = self.render_case(template)
        self.gitlab_exporter.commit_file(
            branch=branch,
            file_path=file_path,
            content=content,
            commit_message=commit_message,
        )
        return PublishResult(
            file_path=file_path,
            content=content,
            commit_message=commit_message,
        )

    def import_into_allure(self, rendered_cases: Iterable[str]) -> None:
        """Push rendered cases to Allure TestOps if a client is configured."""

        if not self.allure_client:
            raise ValueError("Allure TestOps client is not configured")
        self.allure_client.import_cases(rendered_cases)
