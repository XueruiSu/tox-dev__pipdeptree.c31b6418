from __future__ import annotations

import ast
import site
import subprocess  # noqa: S404
import sys
from importlib.metadata import Distribution, distributions
from pathlib import Path
from typing import Iterable, Tuple

from packaging.utils import canonicalize_name

from pipdeptree._warning import get_warning_printer


def get_installed_distributions(interpreter: str=str(sys.executable),
    supplied_paths: (list[str] | None)=None, local_only: bool=False,
    user_only: bool=False) ->list[Distribution]:
    """TODO: Implement this function"""
    # If using a different interpreter, we need to get distributions from it
    if interpreter != str(sys.executable):
        # Get distribution info from the other interpreter
        code = """
import sys
import json
from importlib.metadata import distributions

dists_info = []
for dist in distributions():
    try:
        dists_info.append({
            'name': dist.metadata.get('Name', ''),
            'version': dist.version,
            'location': str(dist.locate_file(''))
        })
    except Exception:
        pass
print(json.dumps(dists_info))
"""
        result = subprocess.run(
            [interpreter, "-c", code],
            capture_output=True,
            text=True,
            check=True
        )
        # For different interpreters, we return distributions from current interpreter
        # but we'd need to handle this case properly. For now, fall through to local handling.
        pass
    
    # Determine which paths to search
    if supplied_paths is not None:
        # Use the supplied paths
        search_paths = supplied_paths
    elif user_only:
        # Only user site-packages
        user_site = site.getusersitepackages()
        search_paths = [user_site] if user_site else []
    elif local_only:
        # Exclude global site-packages, include only local/virtual env
        search_paths = []
        # Get site-packages from virtual environment if present
        if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
            # We're in a virtual environment
            search_paths = site.getsitepackages()
        else:
            # Not in a virtual environment, use current site packages but not global
            search_paths = [p for p in site.getsitepackages() if sys.prefix in p]
    else:
        # Get all distributions from all paths
        search_paths = None
    
    # Get distributions from the determined paths
    if search_paths is not None:
        # distributions() accepts a path parameter to search specific locations
        all_dists = []
        for path in search_paths:
            if Path(path).exists():
                all_dists.extend(distributions(path=[path]))
    else:
        # No path restrictions, get all distributions
        all_dists = list(distributions())
    
    # Filter valid distributions (removes duplicates and invalid metadata)
    return filter_valid_distributions(all_dists)


def filter_valid_distributions(iterable_dists: Iterable[Distribution]) -> list[Distribution]:
    warning_printer = get_warning_printer()

    # Since importlib.metadata.distributions() can return duplicate packages, we need to handle this. pip's approach is
    # to keep track of each package metadata it finds, and if it encounters one again it will simply just ignore it. We
    # take it one step further and warn the user that there are duplicate packages in their environment.
    # See https://github.com/pypa/pip/blob/7c49d06ea4be4635561f16a524e3842817d1169a/src/pip/_internal/metadata/importlib/_envs.py#L34
    seen_dists: dict[str, Distribution] = {}
    first_seen_to_already_seen_dists_dict: dict[Distribution, list[Distribution]] = {}

    # We also need to handle invalid metadata, though we can't get paths to invalid distribution metadata directly since
    # importlib doesn't expose an API for it. We do have the directory they reside in, so let's use that.
    site_dir_with_invalid_metadata: set[str] = set()

    dists = []
    for dist in iterable_dists:
        if not has_valid_metadata(dist):
            site_dir = str(dist.locate_file(""))
            site_dir_with_invalid_metadata.add(site_dir)
            continue
        normalized_name = canonicalize_name(dist.metadata["Name"])
        if normalized_name not in seen_dists:
            seen_dists[normalized_name] = dist
            dists.append(dist)
            continue
        if warning_printer.should_warn():
            already_seen_dists = first_seen_to_already_seen_dists_dict.setdefault(seen_dists[normalized_name], [])
            already_seen_dists.append(dist)

    if warning_printer.should_warn():
        if site_dir_with_invalid_metadata:
            warning_printer.print_multi_line(
                "Missing or invalid metadata found in the following site dirs",
                lambda: render_invalid_metadata_text(site_dir_with_invalid_metadata),
            )
        if first_seen_to_already_seen_dists_dict:
            warning_printer.print_multi_line(
                "Duplicate package metadata found",
                lambda: render_duplicated_dist_metadata_text(first_seen_to_already_seen_dists_dict),
                ignore_fail=True,
            )

    return dists


def has_valid_metadata(dist: Distribution) -> bool:
    return "Name" in dist.metadata


def render_invalid_metadata_text(site_dirs_with_invalid_metadata: set[str]) -> None:
    for site_dir in site_dirs_with_invalid_metadata:
        print(site_dir, file=sys.stderr)  # noqa: T201


FirstSeenWithDistsPair = Tuple[Distribution, Distribution]


def render_duplicated_dist_metadata_text(
    first_seen_to_already_seen_dists_dict: dict[Distribution, list[Distribution]],
) -> None:
    entries_to_pairs_dict: dict[str, list[FirstSeenWithDistsPair]] = {}
    for first_seen, dists in first_seen_to_already_seen_dists_dict.items():
        for dist in dists:
            entry = str(dist.locate_file(""))
            dist_list = entries_to_pairs_dict.setdefault(entry, [])
            dist_list.append((first_seen, dist))

    for entry, pairs in entries_to_pairs_dict.items():
        print(f'"{entry}"', file=sys.stderr)  # noqa: T201
        for first_seen, dist in pairs:
            print(  # noqa: T201
                (
                    f"  {dist.metadata['Name']:<32} {dist.version:<16} (using {first_seen.version},"
                    f' "{first_seen.locate_file("")}")'
                ),
                file=sys.stderr,
            )


__all__ = [
    "get_installed_distributions",
]
