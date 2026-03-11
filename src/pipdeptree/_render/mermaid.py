from __future__ import annotations

import itertools as it
from typing import TYPE_CHECKING, Final

from pipdeptree._models import DistPackage, ReqPackage, ReversedPackageDAG

if TYPE_CHECKING:
    from pipdeptree._models import PackageDAG

_RESERVED_IDS: Final[frozenset[str]] = frozenset(
    [
        "C4Component",
        "C4Container",
        "C4Deployment",
        "C4Dynamic",
        "_blank",
        "_parent",
        "_self",
        "_top",
        "call",
        "class",
        "classDef",
        "click",
        "end",
        "flowchart",
        "flowchart-v2",
        "graph",
        "interpolate",
        "linkStyle",
        "style",
        "subgraph",
    ],
)


def render_mermaid(tree: PackageDAG) -> str:
    """
    Produce a Mermaid flowchart from the dependency graph.

    :param tree: dependency graph

    """
    lines = ["flowchart TD"]
    
    # Counter for generating unique IDs for reserved words
    id_counter = it.count()
    node_ids = {}
    
    def get_node_id(package) -> str:
        """Generate a safe node ID for a package."""
        if isinstance(package, DistPackage):
            key = package.key
        elif isinstance(package, ReqPackage):
            key = package.key
        else:
            key = str(package)
        
        if key not in node_ids:
            # Create a base ID from the key
            base_id = key.replace("-", "_").replace(".", "_")
            
            # If it's a reserved word, add a suffix
            if base_id in _RESERVED_IDS:
                base_id = f"{base_id}_{next(id_counter)}"
            
            node_ids[key] = base_id
        
        return node_ids[key]
    
    def get_node_label(package) -> str:
        """Get the display label for a package."""
        if isinstance(package, DistPackage):
            return f"{package.project_name} {package.version}"
        elif isinstance(package, ReqPackage):
            installed = f" {package.installed_version}" if package.installed_version else ""
            return f"{package.project_name}{installed}"
        else:
            return str(package)
    
    # Collect all nodes and edges
    nodes = set()
    edges = []
    
    # Traverse the tree
    for package, dependencies in tree.items():
        parent_id = get_node_id(package)
        parent_label = get_node_label(package)
        nodes.add((parent_id, parent_label))
        
        for dep in dependencies:
            dep_id = get_node_id(dep)
            dep_label = get_node_label(dep)
            nodes.add((dep_id, dep_label))
            edges.append((parent_id, dep_id))
    
    # Generate node definitions
    for node_id, node_label in sorted(nodes):
        # Escape special characters in labels
        safe_label = node_label.replace('"', '\\"')
        lines.append(f'    {node_id}["{safe_label}"]')
    
    # Generate edge definitions
    for parent_id, child_id in sorted(edges):
        lines.append(f"    {parent_id} --> {child_id}")
    
    return "\n".join(lines)


__all__ = [
    "render_mermaid",
]
