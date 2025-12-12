"""Template rendering helpers for Allure TestOps as Code."""
from __future__ import annotations

import textwrap
from typing import List

from .case_models import TestCaseTemplate


def _build_function_signature(template: TestCaseTemplate) -> str:
    parameters = template.parametrization.arguments if template.parametrization else []
    joined_parameters = ", ".join(parameters)
    return f"def test_{template.name}({joined_parameters}):"


def render_test_case(template: TestCaseTemplate) -> str:
    """Render a Python test case with Allure decorators and AAA sections."""

    decorators: List[str] = ["import allure", "import pytest", ""]
    decorators.extend(template.metadata.decorator_lines())
    decorators.extend(template.formatted_markers())
    if template.parametrization:
        decorators.append(template.parametrization.format_decorator())

    signature = _build_function_signature(template)

    doc_lines = [
        template.metadata.description or template.expected_result,
        *template.metadata.parameter_doc_lines(),
    ]
    docstring = "\n".join(doc_lines)

    body = textwrap.dedent(
        f"""
        {signature}
            \"\"\"{docstring}\"\"\"

            with allure.step('Arrange'):
                {template.arrange}

            with allure.step('Act'):
                {template.act}

            with allure.step('Assert'):
                {template.assert_section}
        """
    ).strip()

    return "\n".join(decorators + [body, ""])
