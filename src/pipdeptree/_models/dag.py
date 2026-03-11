from __future__ import annotations

import sys
from collections import defaultdict, deque
from fnmatch import fnmatch
from itertools import chain
from typing import TYPE_CHECKING, Iterator, List, Mapping

from packaging.utils import canonicalize_name

if TYPE_CHECKING:
    from importlib.metadata import Distribution


from pipdeptree._warning import get_warning_printer

from .package import DistPackage, InvalidRequirementError, ReqPackage


def render_invalid_reqs_text(dist_name_to_invalid_reqs_dict: dict[str, list[str]]) -> None:
    for dist_name, invalid_reqs in dist_name_to_invalid_reqs_dict.items():
        print(dist_name, file=sys.stderr)  # noqa: T201

        for invalid_req in invalid_reqs:
            print(f'  Skipping "{invalid_req}"', file=sys.stderr)  # noqa: T201


class PackageDAG(Mapping[DistPackage, List[ReqPackage]]):
    """
    Representation of Package dependencies as directed acyclic graph using a dict as the underlying datastructure.

    The nodes and their relationships (edges) are internally stored using a map as follows,

    {a: [b, c],
     b: [d],
     c: [d, e],
     d: [e],
     e: [],
     f: [b],
     g: [e, f]}

    Here, node `a` has 2 children nodes `b` and `c`. Consider edge direction from `a` -> `b` and `a` -> `c`
    respectively.

    A node is expected to be an instance of a subclass of `Package`. The keys are must be of class `DistPackage` and
    each item in values must be of class `ReqPackage`. (See also ReversedPackageDAG where the key and value types are
    interchanged).

    """

    @classmethod
    def from_pkgs(cls, pkgs: list[Distribution]) -> PackageDAG:
        """TODO: Implement this function"""
        dist_pkgs = {canonicalize_name(pkg.metadata["Name"]): DistPackage(pkg) for pkg in pkgs}
        dist_name_to_invalid_reqs_dict: dict[str, list[str]] = {}
        m: dict[DistPackage, list[ReqPackage]] = {}
        
        for dist_pkg in dist_pkgs.values():
            m[dist_pkg] = []
            try:
                requirements = dist_pkg.requires()
            except InvalidRequirementError as e:
                dist_name_to_invalid_reqs_dict[dist_pkg.project_name] = e.invalid_requirements
                continue
            
            for req in requirements:
                req_name = canonicalize_name(req.name)
                if req_name in dist_pkgs:
                    req_pkg = ReqPackage(req, dist_pkgs[req_name])
                    m[dist_pkg].append(req_pkg)
        
        if dist_name_to_invalid_reqs_dict:
            warn = get_warning_printer()
            warn("Warning!!! Possibly conflicting dependencies found:")
            render_invalid_reqs_text(dist_name_to_invalid_reqs_dict)
        
        return cls(m)

    def __init__(self, m: dict[DistPackage, list[ReqPackage]]) -> None:
        """
        Initialize the PackageDAG object.

        :param dict m: dict of node objects (refer class docstring)
        :returns: None
        :rtype: NoneType

        """
        """TODO: Implement this function"""
        self._obj = m

    def get_node_as_parent(self, node_key: str) -> (DistPackage | None):
        """
        Get the node from the keys of the dict representing the DAG.

        This method is useful if the dict representing the DAG contains different kind of objects in keys and values.
        Use this method to look up a node obj as a parent (from the keys of the dict) given a node key.

        :param node_key: identifier corresponding to key attr of node obj
        :returns: node obj (as present in the keys of the dict)

        """
        """TODO: Implement this function"""
        for k in self._obj.keys():
            if k.key == node_key:
                return k
        return None

    def get_children(self, node_key: str) -> list[ReqPackage]:
        """
        Get child nodes for a node by its key.

        :param node_key: key of the node to get children of
        :returns: child nodes

        """
        """TODO: Implement this function"""
        node = self.get_node_as_parent(node_key)
        if node is None:
            return []
        return self._obj.get(node, [])

    def filter_nodes(self, include: (list[str] | None), exclude: (set[str] |
        None)) -> PackageDAG:
        """
        Filter nodes in a graph by given parameters.

        If a node is included, then all it's children are also included.

        :param include: list of node keys to include (or None)
        :param exclude: set of node keys to exclude (or None)
        :raises ValueError: If include has node keys that do not exist in the graph
        :returns: filtered version of the graph

        """
        """TODO: Implement this function"""
        # If include is specified, start with those nodes and their descendants
        if include is not None:
            included_keys = set()
            queue = deque(include)
            
            # Check if all include keys exist
            for key in include:
                if self.get_node_as_parent(key) is None:
                    raise ValueError(f"Node key '{key}' does not exist in the graph")
            
            # BFS to find all descendants
            while queue:
                current_key = queue.popleft()
                if current_key in included_keys:
                    continue
                included_keys.add(current_key)
                
                children = self.get_children(current_key)
                for child in children:
                    if child.key not in included_keys:
                        queue.append(child.key)
            
            # Build filtered dict
            filtered = {}
            for node, children in self._obj.items():
                if node.key in included_keys:
                    filtered_children = [c for c in children if c.key in included_keys]
                    filtered[node] = filtered_children
        else:
            filtered = dict(self._obj)
        
        # Apply exclude filter
        if exclude is not None:
            filtered = {k: [c for c in v if c.key not in exclude] 
                       for k, v in filtered.items() 
                       if k.key not in exclude}
        
        return PackageDAG(filtered)

    def reverse(self) -> ReversedPackageDAG:
        """
        Reverse the DAG, or turn it upside-down.

        In other words, the directions of edges of the nodes in the DAG will be reversed.

        Note that this function purely works on the nodes in the graph. This implies that to perform a combination of
        filtering and reversing, the order in which `filter` and `reverse` methods should be applied is important. For
        e.g., if reverse is called on a filtered graph, then only the filtered nodes and it's children will be
        considered when reversing. On the other hand, if filter is called on reversed DAG, then the definition of
        "child" nodes is as per the reversed DAG.

        :returns: DAG in the reversed form

        """
        """TODO: Implement this function"""
        m: defaultdict[ReqPackage, list[DistPackage]] = defaultdict(list)
        
        # Collect all child keys
        child_keys = {c.key for children in self._obj.values() for c in children}
        
        for parent, children in self._obj.items():
            for child in children:
                # Find or create the ReqPackage node for the child
                node = next((r for r in m if r.key == child.key), child)
                m[node].append(parent)
            
            # If parent has no incoming edges, add it with empty list
            if parent.key not in child_keys:
                req_pkg = parent.as_req_of(None)
                if req_pkg not in m:
                    m[req_pkg] = []
        
        return ReversedPackageDAG(dict(m))

    def sort(self) -> PackageDAG:
        """
        Return sorted tree in which the underlying _obj dict is an dict, sorted alphabetically by the keys.

        :returns: Instance of same class with dict

        """
        """TODO: Implement this function"""
        sorted_items = sorted(self._obj.items(), key=lambda x: x[0].key)
        sorted_dict = {k: sorted(v, key=lambda x: x.key) for k, v in sorted_items}
        return PackageDAG(sorted_dict)

    def __getitem__(self, arg: DistPackage) -> (list[ReqPackage] | None):
        """TODO: Implement this function"""
        return self._obj[arg]

    def __iter__(self) -> Iterator[DistPackage]:
        """TODO: Implement this function"""
        return iter(self._obj)

    def __len__(self) -> int:
        """TODO: Implement this function"""
        return len(self._obj)


class ReversedPackageDAG(PackageDAG):
    """
    Representation of Package dependencies in the reverse order.

    Similar to it's super class `PackageDAG`, the underlying datastructure is a dict, but here the keys are expected to
    be of type `ReqPackage` and each item in the values of type `DistPackage`.

    Typically, this object will be obtained by calling `PackageDAG.reverse`.

    """

    def reverse(self) -> PackageDAG:  # type: ignore[override]
        """
        Reverse the already reversed DAG to get the PackageDAG again.

        :returns: reverse of the reversed DAG

        """
        m: defaultdict[DistPackage, list[ReqPackage]] = defaultdict(list)
        child_keys = {r.key for r in chain.from_iterable(self._obj.values())}
        for k, vs in self._obj.items():
            for v in vs:
                assert isinstance(v, DistPackage)
                node = next((p for p in m if p.key == v.key), v.as_parent_of(None))
                m[node].append(k)
            if k.key not in child_keys:
                assert isinstance(k, ReqPackage)
                assert k.dist is not None
                m[k.dist] = []
        return PackageDAG(dict(m))


__all__ = [
    "PackageDAG",
    "ReversedPackageDAG",
]
