from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class RuleViolation:
    file_path: Path
    test_name: str
    rule: str
    message: str
    autofix_applied: bool = False
    autofix_available: bool = False


@dataclass
class LintResult:
    file_path: Path
    test_name: str
    violations: List[RuleViolation]


class TestOpsLinter:
    AAA_MARKERS = ["Arrange", "Act", "Assert"]

    def __init__(self, root: Path) -> None:
        self.root = root

    def lint_paths(self, paths: Iterable[Path], apply_fixes: bool = False) -> List[RuleViolation]:
        violations: List[RuleViolation] = []
        for path in paths:
            violations.extend(self.lint_file(path, apply_fixes))
        return violations

    def lint_file(self, path: Path, apply_fixes: bool = False) -> List[RuleViolation]:
        source = path.read_text().splitlines()
        module = ast.parse("\n".join(source))
        file_violations: List[RuleViolation] = []

        for node in [n for n in ast.walk(module) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]:
            file_violations.extend(
                self._lint_function(node, source, path, apply_fixes)
            )

        if apply_fixes:
            path.write_text("\n".join(source) + "\n")

        return file_violations

    def _lint_function(
        self, node: ast.FunctionDef, source: List[str], path: Path, apply_fixes: bool
    ) -> List[RuleViolation]:
        violations: List[RuleViolation] = []

        self._ensure_allure_import(source, apply_fixes, path, violations)
        violations.extend(
            self._check_decorators(node, source, path, apply_fixes)
        )
        violations.extend(
            self._check_aaa(node, source, path, apply_fixes)
        )
        violations.extend(
            self._check_expected_step(node, source, path, apply_fixes)
        )
        return violations

    def _ensure_allure_import(
        self,
        source: List[str],
        apply_fixes: bool,
        path: Path,
        violations: List[RuleViolation],
    ) -> None:
        if any(line.startswith("import allure") or " import allure" in line for line in source):
            return

        violation = RuleViolation(
            file_path=path,
            test_name="",
            rule="decorators",
            message="Отсутствует import allure",
            autofix_applied=False,
            autofix_available=True,
        )
        if apply_fixes:
            insert_at = self._first_non_comment_index(source)
            source.insert(insert_at, "import allure")
            violation.autofix_applied = True
        violations.append(violation)

    def _first_non_comment_index(self, source: List[str]) -> int:
        for idx, line in enumerate(source):
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                return idx
        return len(source)

    def _check_decorators(
        self, node: ast.FunctionDef, source: List[str], path: Path, apply_fixes: bool
    ) -> List[RuleViolation]:
        violations: List[RuleViolation] = []
        decorator_names = {
            self._get_decorator_name(dec) for dec in node.decorator_list
        }

        required = {
            "allure.title": "@allure.title('TODO: add readable title')",
            "allure.tag": "@allure.tag('auto-added')",
            "allure.label": "@allure.label('owner', 'qa')",
        }

        for name, template in required.items():
            if name not in decorator_names:
                violation = RuleViolation(
                    file_path=path,
                    test_name=node.name,
                    rule="decorators",
                    message=f"Отсутствует обязательный декоратор {name}",
                    autofix_available=True,
                )
                if apply_fixes:
                    def_line_index = node.lineno - 1
                    source.insert(def_line_index, template)
                    violation.autofix_applied = True
                    # поправить номера строк для узлов не требуется для базового сценария
                violations.append(violation)
        return violations

    def _get_decorator_name(self, dec: ast.AST) -> Optional[str]:
        if isinstance(dec, ast.Call):
            return self._get_decorator_name(dec.func)
        if isinstance(dec, ast.Attribute):
            return f"{self._get_name(dec.value)}.{dec.attr}"
        if isinstance(dec, ast.Name):
            return dec.id
        return None

    def _get_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        return ""

    def _check_aaa(
        self, node: ast.FunctionDef, source: List[str], path: Path, apply_fixes: bool
    ) -> List[RuleViolation]:
        violations: List[RuleViolation] = []
        body_slice = slice(node.lineno - 1, node.end_lineno)
        function_lines = source[body_slice]

        marker_positions = [
            self._find_marker(function_lines, marker) for marker in self.AAA_MARKERS
        ]

        missing_markers = [
            marker for marker, pos in zip(self.AAA_MARKERS, marker_positions) if pos is None
        ]
        out_of_order = any(
            earlier is not None
            and later is not None
            and earlier > later
            for earlier, later in zip(marker_positions, marker_positions[1:])
        )

        if missing_markers or out_of_order:
            violation = RuleViolation(
                file_path=path,
                test_name=node.name,
                rule="aaa",
                message="Требуется структура Arrange/Act/Assert",
                autofix_available=True,
            )
            if apply_fixes:
                indent = " " * (node.col_offset + 4)
                insert_at = self._body_insert_index(node, source)
                for marker in self.AAA_MARKERS:
                    if self._find_marker(function_lines, marker) is None:
                        source.insert(insert_at, f"{indent}# {marker}")
                        insert_at += 1
                violation.autofix_applied = True
            violations.append(violation)
        return violations

    def _find_marker(self, lines: List[str], marker: str) -> Optional[int]:
        for idx, line in enumerate(lines):
            if f"# {marker}" in line:
                return idx
        return None

    def _body_insert_index(self, node: ast.FunctionDef, source: List[str]) -> int:
        insert_at = node.body[0].lineno if node.body else node.lineno
        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
            node.body[0].value, ast.Constant
        ) and isinstance(node.body[0].value.value, str):
            insert_at = node.body[0].end_lineno or insert_at
        return insert_at

    def _check_expected_step(
        self, node: ast.FunctionDef, source: List[str], path: Path, apply_fixes: bool
    ) -> List[RuleViolation]:
        violations: List[RuleViolation] = []
        body_slice = slice(node.lineno - 1, node.end_lineno)
        function_lines = source[body_slice]

        has_expected = any(
            "allure.step" in line and "Expected" in line for line in function_lines
        ) or any("Expected" in line and "#" in line for line in function_lines)

        if not has_expected:
            violation = RuleViolation(
                file_path=path,
                test_name=node.name,
                rule="expected",
                message="Не описан ожидаемый результат через allure.step",
                autofix_available=True,
            )
            if apply_fixes:
                indent = " " * (node.col_offset + 4)
                insert_at = self._find_assert_index(function_lines)
                absolute_index = (node.lineno - 1) + insert_at
                source.insert(
                    absolute_index,
                    f"{indent}with allure.step(\"Expected: TODO описать результат\"):",
                )
                source.insert(absolute_index + 1, f"{indent}    pass")
                violation.autofix_applied = True
            violations.append(violation)
        return violations

    def _find_assert_index(self, function_lines: List[str]) -> int:
        for idx, line in enumerate(function_lines):
            if "Assert" in line:
                return idx + 1
        return len(function_lines)


def discover_test_files(root: Path, path: Optional[str] = None) -> List[Path]:
    base = root / path if path else root
    if base.is_file():
        return [base]
    return sorted(base.glob("tests/**/*.py"))
