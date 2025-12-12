"""Data models describing an Allure TestOps case template."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence


@dataclass
class AllureLabel:
    """Represents a custom Allure label."""

    name: str
    value: str


@dataclass
class AllureLink:
    """Represents an Allure link (issue, tms, etc.)."""

    url: str
    name: Optional[str] = None
    link_type: str = "issue"


@dataclass
class ParameterSet:
    """Pytest parametrization data."""

    arguments: Sequence[str]
    values: Sequence[Sequence[object]]
    ids: Optional[Sequence[str]] = None

    def format_decorator(self) -> str:
        ids_part = "" if not self.ids else f", ids={self.ids!r}"
        if len(self.arguments) == 1:
            argument = self.arguments[0]
            values_repr = ", ".join(
                repr(value[0]) if isinstance(value, (list, tuple)) else repr(value)
                for value in self.values
            )
            return f"@pytest.mark.parametrize('{argument}', [{values_repr}]{ids_part})"

        quoted_args = ", ".join(f"'{arg}'" for arg in self.arguments)
        values_repr = ", ".join(str(tuple(v)) for v in self.values)
        args_part = f"({quoted_args})" if len(self.arguments) > 1 else quoted_args
        return f"@pytest.mark.parametrize({args_part}, [{values_repr}]{ids_part})"


@dataclass
class AllureMetadata:
    """Allure decorators and descriptive attributes for a test case."""

    title: str
    severity: Optional[str] = None
    epic: Optional[str] = None
    feature: Optional[str] = None
    story: Optional[str] = None
    description: Optional[str] = None
    labels: List[AllureLabel] = field(default_factory=list)
    links: List[AllureLink] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    parameters: Dict[str, object] = field(default_factory=dict)

    def decorator_lines(self) -> List[str]:
        decorators: List[str] = [f"@allure.title('{self.title}')"]

        if self.severity:
            decorators.append(f"@allure.severity(allure.severity_level.{self.severity})")
        for attr, decorator in (
            (self.epic, "epic"),
            (self.feature, "feature"),
            (self.story, "story"),
        ):
            if attr:
                decorators.append(f"@allure.{decorator}('{attr}')")

        if self.tags:
            tag_values = ", ".join(f"'{tag}'" for tag in self.tags)
            decorators.append(f"@allure.tag({tag_values})")

        for label in self.labels:
            decorators.append(f"@allure.label('{label.name}', '{label.value}')")
        for link in self.links:
            link_name = f", name='{link.name}'" if link.name else ""
            decorators.append(
                f"@allure.link('{link.url}'{link_name}, link_type='{link.link_type}')"
            )
        return decorators

    def parameter_doc_lines(self) -> Iterable[str]:
        if not self.parameters:
            return []

        return [
            "Parameters:",
            *(
                f"    {name}: {value}" for name, value in self.parameters.items()
            ),
        ]


@dataclass
class TestCaseTemplate:
    """AAA-structured test template enriched with Allure metadata."""

    __test__ = False

    name: str
    arrange: str
    act: str
    assert_section: str
    expected_result: str
    metadata: AllureMetadata
    parametrization: Optional[ParameterSet] = None
    markers: List[str] = field(default_factory=list)

    def formatted_markers(self) -> List[str]:
        return [f"@pytest.mark.{marker}" for marker in self.markers]
