from __future__ import annotations

import sys
from enum import Enum
from typing import Callable

WarningType = Enum("WarningType", ["SILENCE", "SUPPRESS", "FAIL"])


class WarningPrinter:
    """Non-thread safe class that handles printing warning logic."""

    def __init__(self, warning_type: WarningType=WarningType.SUPPRESS) ->None:
        """TODO: Implement this function"""
        self._warning_type = warning_type
        self._has_warned_with_failure = False

    @property
    def warning_type(self) ->WarningType:
        """TODO: Implement this function"""
        return self._warning_type

    @warning_type.setter
    def warning_type(self, new_warning_type: WarningType) ->None:
        """TODO: Implement this function"""
        self._warning_type = new_warning_type

    def should_warn(self) ->bool:
        """TODO: Implement this function"""
        return self._warning_type != WarningType.SILENCE

    def has_warned_with_failure(self) ->bool:
        """TODO: Implement this function"""
        return self._has_warned_with_failure

    def print_single_line(self, line: str) ->None:
        """TODO: Implement this function"""
        if self.should_warn():
            print(line, file=sys.stderr)
            if self._warning_type == WarningType.FAIL:
                self._has_warned_with_failure = True

    def print_multi_line(self, summary: str, print_func: Callable[[], None],
        ignore_fail: bool=False) ->None:
        """
        Print a multi-line warning, delegating most of the printing logic to the caller.

        :param summary: a summary of the warning
        :param print_func: a callback that the caller passes that performs most of the multi-line printing
        :param ignore_fail: if True, this warning won't be a fail when `self.warning_type == WarningType.FAIL`
        """
        """TODO: Implement this function"""
        if self.should_warn():
            print(summary, file=sys.stderr)
            print_func()
            if self._warning_type == WarningType.FAIL and not ignore_fail:
                self._has_warned_with_failure = True


_shared_warning_printer = WarningPrinter()


def get_warning_printer() -> WarningPrinter:
    """Shared warning printer, representing a module-level singleton object."""
    return _shared_warning_printer


__all__ = ["WarningPrinter", "get_warning_printer"]
