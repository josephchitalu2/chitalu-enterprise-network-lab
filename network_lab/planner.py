"""Deterministic IPv4 subnet allocation from host requirements."""
from __future__ import annotations
import ipaddress
import re
from collections.abc import Mapping, Sequence
from typing import Any

_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,31}$")
_MAX_SEGMENTS = 128
_MAX_HOSTS = 1_000_000

class PlanError(ValueError):
    """Invalid or impossible subnet allocation request."""

def _block_size(hosts: int) -> int:
    required = max(4, hosts + 2)
    return 1 << (required - 1).bit_length()

def plan_subnets(parent_cidr: str, segment_specs: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Allocate largest subnets first; return results in original input order."""
    try:
        parent = ipaddress.ip_network(parent_cidr, strict=True)
    except (TypeError, ValueError) as exc:
        raise PlanError(f"Invalid parent CIDR: {parent_cidr!r}") from exc
    if not isinstance(parent, ipaddress.IPv4Network):
        raise PlanError("Only IPv4 parent networks are supported.")
    if not isinstance(segment_specs, Sequence) or isinstance(segment_specs, (str, bytes)):
        raise PlanError("Segments must be an array.")
    if not segment_specs or len(segment_specs) > _MAX_SEGMENTS:
        raise PlanError(f"Supply between 1 and {_MAX_SEGMENTS} segments.")

    normalised = []
    seen = set()
    for index, spec in enumerate(segment_specs):
        if not isinstance(spec, Mapping) or set(spec) != {"name", "hosts"}:
            raise PlanError(f"Segment {index + 1} must contain only name and hosts.")
        name, hosts = spec["name"], spec["hosts"]
        if not isinstance(name, str) or not _NAME.fullmatch(name):
            raise PlanError(f"Segment {index + 1} has an invalid name.")
        if name.casefold() in seen:
            raise PlanError(f"Duplicate segment name: {name}")
        seen.add(name.casefold())
        if isinstance(hosts, bool) or not isinstance(hosts, int) or not 1 <= hosts <= _MAX_HOSTS:
            raise PlanError(f"Host count for {name} must be between 1 and {_MAX_HOSTS}.")
        normalised.append((index, name, hosts))

    cursor = int(parent.network_address)
    parent_end = int(parent.broadcast_address)
    planned = []
    for original_index, name, hosts in sorted(normalised, key=lambda item: (-item[2], item[0])):
        size = _block_size(hosts)
        prefix = 32 - (size.bit_length() - 1)
        if prefix < parent.prefixlen:
            raise PlanError(f"Parent {parent.with_prefixlen} cannot fit segment {name}.")
        start = ((cursor + size - 1) // size) * size
        end = start + size - 1
        if end > parent_end:
            raise PlanError(f"Parent {parent.with_prefixlen} cannot fit segment {name} ({hosts} hosts).")
        network = ipaddress.IPv4Network((start, prefix))
        usable = network.num_addresses - 2
        planned.append((original_index, {
            "name": name,
            "requested_hosts": hosts,
            "network": network.with_prefixlen,
            "gateway": str(network.network_address + 1),
            "first_usable": str(network.network_address + 1),
            "last_usable": str(network.broadcast_address - 1),
            "broadcast": str(network.broadcast_address),
            "usable_hosts": usable,
            "spare_hosts": usable - hosts,
        }))
        cursor = end + 1
    return [item for _, item in sorted(planned, key=lambda pair: pair[0])]
