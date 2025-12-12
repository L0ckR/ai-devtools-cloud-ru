from __future__ import annotations

import argparse
from pathlib import Path
from typing import List

from .rules import TestOpsLinter, RuleViolation, discover_test_files


def format_violation(violation: RuleViolation) -> str:
    status = "fixed" if violation.autofix_applied else (
        "fixable" if violation.autofix_available else ""
    )
    status_suffix = f" [{status}]" if status else ""
    target = f"{violation.test_name}" if violation.test_name else "file"
    return f"{violation.file_path}:{target}: {violation.rule} — {violation.message}{status_suffix}"


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TestOps Copilot linter")
    parser.add_argument("--path", default=None, help="Путь к тестам (файл или папка)")
    parser.add_argument("--fix", action="store_true", help="Применить автофиксы")
    args = parser.parse_args(argv)

    project_root = Path.cwd()
    files = discover_test_files(project_root, args.path)
    linter = TestOpsLinter(project_root)
    violations = linter.lint_paths(files, apply_fixes=args.fix)

    for violation in violations:
        print(format_violation(violation))

    missing = [v for v in violations if not v.autofix_applied]
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
