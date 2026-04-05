"""Utilities for generating Allure-compliant test case templates and exporting them.

The package bundles:
- domain models for Allure TestOps cases
- rendering helpers for Arrange/Act/Assert pytest tests
- integrations with GitLab and Allure TestOps
- parsers for UI outlines and OpenAPI 3.0 specs
- a high-level `TestOpsCopilot` orchestrator that builds prompts and publishes artifacts
"""
from .case_models import (
    AllureLabel,
    AllureLink,
    AllureMetadata,
    ParameterSet,
    TestCaseTemplate,
)
from .templates import render_test_case
from .gitlab_export import GitLabExporter
from .allure_testops import AllureTestOpsClient
from .ui_parser import (
    CatalogEntry,
    FreeTierRule,
    ServiceConfiguration,
    UIAction,
    UIPage,
    UIScenario,
    UIScenarioParser,
)
from .openapi_importer import (
    OpenAPINormalized,
    OpenAPINormalizer,
    OperationSpec,
    ParameterSpec,
    ResourceSummary,
)
from .copilot import PublishResult, TestOpsCopilot
from .llm_client import LLMClient

__all__ = [
    "AllureLabel",
    "AllureLink",
    "AllureMetadata",
    "ParameterSet",
    "TestCaseTemplate",
    "render_test_case",
    "GitLabExporter",
    "AllureTestOpsClient",
    "CatalogEntry",
    "FreeTierRule",
    "ServiceConfiguration",
    "UIAction",
    "UIPage",
    "UIScenario",
    "UIScenarioParser",
    "OpenAPINormalized",
    "OpenAPINormalizer",
    "OperationSpec",
    "ParameterSpec",
    "ResourceSummary",
    "PublishResult",
    "TestOpsCopilot",
    "LLMClient",
]
