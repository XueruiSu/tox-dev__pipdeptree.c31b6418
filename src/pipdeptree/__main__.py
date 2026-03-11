"""The main entry point used for CLI."""

from __future__ import annotations

import sys
from typing import Sequence

from pipdeptree._cli import get_options
from pipdeptree._detect_env import detect_active_interpreter
from pipdeptree._discovery import get_installed_distributions
from pipdeptree._models import PackageDAG
from pipdeptree._render import render
from pipdeptree._validate import validate
from pipdeptree._warning import WarningPrinter, WarningType, get_warning_printer


def main(args: (Sequence[str] | None)=None) ->(int | None):
    """CLI - The main function called as entry point."""
    """TODO: Implement this function"""
    options = get_options(args)
    interpreter = detect_active_interpreter()
    pkgs = get_installed_distributions(interpreter=interpreter, local_only=options.local_only)
    tree = PackageDAG.from_pkgs(pkgs)
    warning_printer = get_warning_printer(options.warn)
    validate(tree, options, warning_printer)
    render(options, tree, warning_printer)
    return _determine_return_code(warning_printer)


def _determine_return_code(warning_printer: WarningPrinter) -> int:
    return 1 if warning_printer.has_warned_with_failure() else 0


if __name__ == "__main__":
    sys.exit(main())
