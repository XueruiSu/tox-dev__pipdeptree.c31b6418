from __future__ import annotations

import json
from itertools import chain
from typing import TYPE_CHECKING, Any

from pipdeptree._models import ReqPackage

if TYPE_CHECKING:
    from pipdeptree._models import DistPackage, PackageDAG


def render_json_tree(tree: PackageDAG) -> str:
    """
    Convert the tree into a nested json representation.

    The json repr will be a list of hashes, each hash having the following fields:

      - package_name
      - key
      - required_version
      - installed_version
      - dependencies: list of dependencies

    :param tree: dependency tree
    :returns: json representation of the tree

    """
    def package_to_dict(package: DistPackage, dependencies: list[ReqPackage]) -> dict[str, Any]:
        """Convert a package and its dependencies to a dictionary."""
        return {
            "package_name": package.project_name,
            "key": package.key,
            "required_version": getattr(package, "required_version", None),
            "installed_version": package.version,
            "dependencies": [
                package_to_dict(dep.dist, tree.get(dep.dist, []))
                for dep in dependencies
            ]
        }
    
    # Get root packages (packages that are not dependencies of others)
    all_packages = set(tree.keys())
    dependencies = set(chain.from_iterable(
        dep.dist for dep in deps
        for deps in tree.values()
    ))
    root_packages = all_packages - dependencies
    
    # Build the tree starting from root packages
    result = [
        package_to_dict(package, tree.get(package, []))
        for package in sorted(root_packages, key=lambda p: p.key)
    ]
    
    return json.dumps(result, indent=4)


__all__ = [
    "render_json_tree",
]
