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
    tree = tree.sort()
    branch_keys = {r.key for r in chain.from_iterable(tree.values())}
    nodes = [p for p in tree if p.key not in branch_keys]

    def aux(node: (DistPackage | ReqPackage), parent: (DistPackage | ReqPackage |
        None)=None, cur_chain: (list[str] | None)=None) ->dict[str, Any]:
        """TODO: Implement this function"""
        if cur_chain is None:
            cur_chain = []
    
        # Detect circular dependencies
        if node.key in cur_chain:
            return {
                "package_name": node.project_name if isinstance(node, ReqPackage) else node.project_name,
                "key": node.key,
                "required_version": node.required_version if isinstance(node, ReqPackage) else node.version,
                "installed_version": node.installed_version if isinstance(node, ReqPackage) else node.version,
                "dependencies": []
            }
    
        new_chain = cur_chain + [node.key]
    
        # Build the node representation
        if isinstance(node, ReqPackage):
            node_dict = {
                "package_name": node.project_name,
                "key": node.key,
                "required_version": node.required_version,
                "installed_version": node.installed_version,
            }
        else:  # DistPackage
            node_dict = {
                "package_name": node.project_name,
                "key": node.key,
                "required_version": node.version,
                "installed_version": node.version,
            }
    
        # Get dependencies from the tree
        dependencies = []
        if node.key in tree:
            for dep in tree[node.key]:
                dependencies.append(aux(dep, node, new_chain))
    
        node_dict["dependencies"] = dependencies
    
        return node_dict

    return json.dumps([aux(p) for p in nodes], indent=4)


__all__ = [
    "render_json_tree",
]
