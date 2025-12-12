"""Utilities for parsing UI scenarios described in free text.

The parser expects a simple, human-friendly outline that highlights the
main surfaces we care about when generating UI cases:

* **Page** – general expectations about a landing or detail page.
* **Catalog** – entries inside the product catalog (filters, search,
  drill-down steps).
* **Configuration** – service-specific knobs that must be validated.
* **Free tier** – quotas and guardrails relevant to free plans.

Input format
============

The parser works with a lightweight outline. Each non-empty line starts
with a keyword followed by a colon. For instance::

    Page: Price calculator landing — check hero block, navigation
    Action: Open calculator and accept cookies
    Action: Switch language to EN
    Catalog: Compute — cards should show price/month and badges
    Configuration: VM cpu=4, ram=8GiB, os=Ubuntu 22.04, gpu=none
    Configuration: Disk type=network-ssd, size=100GiB, availability=2AZ
    Free tier: VM 1 vCPU + 1GiB RAM, disk 20GiB, limit 1 per org

The parser groups consecutive ``Action`` lines under the last page or
catalog entry, detects configuration and free tier items, and produces a
structured :class:`UIScenario` that can be consumed by the test-case
generator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class UIAction:
    """Single UI step with an optional expected outcome."""

    description: str
    expected: Optional[str] = None


@dataclass
class UIPage:
    """High-level page description and its user actions."""

    name: str
    goals: List[str] = field(default_factory=list)
    actions: List[UIAction] = field(default_factory=list)


@dataclass
class CatalogEntry:
    """Catalog block that can be opened from the price calculator."""

    name: str
    expectations: List[str] = field(default_factory=list)
    actions: List[UIAction] = field(default_factory=list)


@dataclass
class ServiceConfiguration:
    """Explicit service configuration mentioned in the outline."""

    service: str
    settings: Dict[str, str] = field(default_factory=dict)
    raw: str = ""


@dataclass
class FreeTierRule:
    """Constraints for the free tier that need validation."""

    service: str
    quotas: Dict[str, str] = field(default_factory=dict)
    raw: str = ""


@dataclass
class UIScenario:
    """Aggregate of all UI-specific entities."""

    pages: List[UIPage] = field(default_factory=list)
    catalog: List[CatalogEntry] = field(default_factory=list)
    configurations: List[ServiceConfiguration] = field(default_factory=list)
    free_tier: List[FreeTierRule] = field(default_factory=list)

    def to_case_hints(self) -> Dict[str, List[str]]:
        """Render a simplified mapping that can be fed into LLM prompts.

        The mapping is compact and keeps the items in user-facing order,
        which is convenient when constructing multi-turn prompts for test
        generation.
        """

        hints: Dict[str, List[str]] = {
            "pages": [
                f"{page.name}: {'; '.join(page.goals)}"
                if page.goals
                else page.name
                for page in self.pages
            ],
            "catalog": [
                f"{item.name}: {'; '.join(item.expectations)}"
                if item.expectations
                else item.name
                for item in self.catalog
            ],
            "configurations": [cfg.raw or cfg.service for cfg in self.configurations],
            "free_tier": [rule.raw or rule.service for rule in self.free_tier],
        }
        return hints


class UIScenarioParser:
    """Parse raw UI outlines into structured entities."""

    def parse(self, content: str) -> UIScenario:
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        scenario = UIScenario()
        last_page: Optional[UIPage] = None
        last_catalog: Optional[CatalogEntry] = None

        for line in lines:
            lower = line.lower()
            if lower.startswith("page:") or lower.startswith("страница:"):
                page = self._parse_page(line)
                scenario.pages.append(page)
                last_page = page
                last_catalog = None
            elif lower.startswith("catalog:") or lower.startswith("каталог:"):
                catalog = self._parse_catalog(line)
                scenario.catalog.append(catalog)
                last_catalog = catalog
                last_page = None
            elif lower.startswith("action:") or lower.startswith("шаг:"):
                action = self._parse_action(line)
                if last_page:
                    last_page.actions.append(action)
                elif last_catalog:
                    last_catalog.actions.append(action)
                else:
                    scenario.pages.append(
                        UIPage(name="Unbound action", actions=[action])
                    )
            elif lower.startswith("configuration:") or lower.startswith(
                "конфигурация:"
            ):
                scenario.configurations.append(self._parse_configuration(line))
            elif lower.startswith("free tier:") or lower.startswith(
                "бесплатный тариф:"
            ):
                scenario.free_tier.append(self._parse_free_tier(line))
            else:
                self._attach_free_text(line, scenario, last_page, last_catalog)

        return scenario

    def _parse_page(self, line: str) -> UIPage:
        value = line.split(":", 1)[1].strip()
        parts = [p.strip() for p in value.split("—") if p.strip()]
        name = parts[0]
        goals = parts[1].split(",") if len(parts) > 1 else []
        goals = [goal.strip() for goal in goals if goal.strip()]
        return UIPage(name=name, goals=goals)

    def _parse_catalog(self, line: str) -> CatalogEntry:
        value = line.split(":", 1)[1].strip()
        parts = [p.strip() for p in value.split("—") if p.strip()]
        name = parts[0]
        expectations = parts[1].split(",") if len(parts) > 1 else []
        expectations = [item.strip() for item in expectations if item.strip()]
        return CatalogEntry(name=name, expectations=expectations)

    def _parse_action(self, line: str) -> UIAction:
        value = line.split(":", 1)[1].strip()
        if "→" in value:
            description, expected = [part.strip() for part in value.split("→", 1)]
            return UIAction(description=description, expected=expected)
        return UIAction(description=value)

    def _parse_configuration(self, line: str) -> ServiceConfiguration:
        value = line.split(":", 1)[1].strip()
        service, *rest = value.split(" ", 1)
        settings = self._parse_key_values(rest[0] if rest else "")
        return ServiceConfiguration(service=service, settings=settings, raw=value)

    def _parse_free_tier(self, line: str) -> FreeTierRule:
        value = line.split(":", 1)[1].strip()
        service, *rest = value.split(" ", 1)
        quotas = self._parse_key_values(rest[0] if rest else "")
        return FreeTierRule(service=service, quotas=quotas, raw=value)

    def _parse_key_values(self, text: str) -> Dict[str, str]:
        pairs = [segment.strip() for segment in text.split(",") if segment.strip()]
        result: Dict[str, str] = {}
        for pair in pairs:
            if "=" in pair:
                key, value = pair.split("=", 1)
                result[key.strip()] = value.strip()
        return result

    def _attach_free_text(
        self,
        line: str,
        scenario: UIScenario,
        last_page: Optional[UIPage],
        last_catalog: Optional[CatalogEntry],
    ) -> None:
        """Attach free-form text to the most recent page or catalog entry."""

        if last_page:
            last_page.goals.append(line)
        elif last_catalog:
            last_catalog.expectations.append(line)
        else:
            # If we cannot classify the line, capture it as a synthetic page
            scenario.pages.append(UIPage(name="General", goals=[line]))
