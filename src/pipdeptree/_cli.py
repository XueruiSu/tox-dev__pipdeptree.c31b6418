from __future__ import annotations

import enum
import sys
from argparse import Action, ArgumentDefaultsHelpFormatter, ArgumentParser, Namespace
from typing import Any, Sequence, cast

from pipdeptree._warning import WarningType

from .version import __version__


class Options(Namespace):
    freeze: bool
    python: str
    path: list[str]
    all: bool
    local_only: bool
    user_only: bool
    warn: WarningType
    reverse: bool
    packages: str
    exclude: str
    json: bool
    json_tree: bool
    mermaid: bool
    output_format: str | None
    depth: float
    encoding: str
    license: bool


class _Formatter(ArgumentDefaultsHelpFormatter):
    def __init__(self, prog: str) -> None:
        super().__init__(prog, max_help_position=22, width=240)


def build_parser() ->ArgumentParser:
    """TODO: Implement this function"""
    parser = ArgumentParser(
        description="Dependency tree of the installed python packages",
        formatter_class=_Formatter,
    )
    
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    
    parser.add_argument(
        "-f", "--freeze",
        action="store_true",
        help="print names so as to write freeze files",
    )
    
    parser.add_argument(
        "--python",
        default=sys.executable,
        help="python interpreter path",
    )
    
    parser.add_argument(
        "--path",
        action="append",
        default=[],
        help="restrict to specific sys.path entry",
    )
    
    parser.add_argument(
        "-a", "--all",
        action="store_true",
        help="list all packages",
    )
    
    parser.add_argument(
        "-l", "--local-only",
        action="store_true",
        help="only show packages installed in local environment",
    )
    
    parser.add_argument(
        "-u", "--user-only",
        action="store_true",
        help="only show packages installed in user site-packages",
    )
    
    parser.add_argument(
        "-w", "--warn",
        action=EnumAction,
        type=WarningType,
        default="suppress",
        help="warning control",
    )
    
    parser.add_argument(
        "-r", "--reverse",
        action="store_true",
        help="render the tree in reverse fashion",
    )
    
    parser.add_argument(
        "-p", "--packages",
        default="",
        help="comma separated list of packages to show",
    )
    
    parser.add_argument(
        "-e", "--exclude",
        default="",
        help="comma separated list of packages to exclude",
    )
    
    parser.add_argument(
        "-j", "--json",
        action="store_true",
        help="output in JSON format",
    )
    
    parser.add_argument(
        "--json-tree",
        action="store_true",
        help="output in JSON format as tree",
    )
    
    parser.add_argument(
        "--mermaid",
        action="store_true",
        help="output in Mermaid format",
    )
    
    parser.add_argument(
        "--output-format",
        help="output format",
    )
    
    parser.add_argument(
        "-d", "--depth",
        type=float,
        default=float("inf"),
        help="limit the depth of the tree",
    )
    
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="output encoding",
    )
    
    parser.add_argument(
        "--license",
        action="store_true",
        help="show license information",
    )
    
    return parser


def get_options(args: Sequence[str] | None) -> Options:
    parser = build_parser()
    parsed_args = parser.parse_args(args)

    if parsed_args.exclude and (parsed_args.all or parsed_args.packages):
        return parser.error("cannot use --exclude with --packages or --all")
    if parsed_args.license and parsed_args.freeze:
        return parser.error("cannot use --license with --freeze")
    if parsed_args.path and (parsed_args.local_only or parsed_args.user_only):
        return parser.error("cannot use --path with --user-only or --local-only")

    return cast(Options, parsed_args)


class EnumAction(Action):
    """
    Generic action that exists to convert a string into a Enum value that is then added into a `Namespace` object.

    This custom action exists because argparse doesn't have support for enums.

    References
    ----------
    - https://github.com/python/cpython/issues/69247#issuecomment-1308082792
    - https://docs.python.org/3/library/argparse.html#action-classes

    """

    def __init__(  # noqa: PLR0913, PLR0917
        self,
        option_strings: list[str],
        dest: str,
        nargs: str | None = None,
        const: Any | None = None,
        default: Any | None = None,
        type: Any | None = None,  # noqa: A002
        choices: Any | None = None,
        required: bool = False,  # noqa: FBT001, FBT002
        help: str | None = None,  # noqa: A002
        metavar: str | None = None,
    ) -> None:
        if not type or not issubclass(type, enum.Enum):
            msg = "type must be a subclass of Enum"
            raise TypeError(msg)
        if not isinstance(default, str):
            msg = "default must be defined with a string value"
            raise TypeError(msg)

        choices = tuple(e.name.lower() for e in type)
        if default not in choices:
            msg = "default value should be among the enum choices"
            raise ValueError(msg)

        super().__init__(
            option_strings=option_strings,
            dest=dest,
            nargs=nargs,
            const=const,
            default=default,
            type=None,  # We return None here so that we default to str.
            choices=choices,
            required=required,
            help=help,
            metavar=metavar,
        )

        self._enum = type

    def __call__(
        self,
        parser: ArgumentParser,  # noqa: ARG002
        namespace: Namespace,
        value: Any,
        option_string: str | None = None,  # noqa: ARG002
    ) -> None:
        value = value or self.default
        value = next(e for e in self._enum if e.name.lower() == value)
        setattr(namespace, self.dest, value)


__all__ = [
    "Options",
    "get_options",
]
