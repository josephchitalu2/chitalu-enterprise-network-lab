"""Explainable first-match segmentation policy simulator with default deny."""
from __future__ import annotations
from collections.abc import Mapping, Sequence
from typing import Any

_PROTOCOLS = {"any", "tcp", "udp", "icmp"}
_ACTIONS = {"allow", "deny"}

class PolicyError(ValueError):
    """Malformed policy rules or packet inputs."""

def _label(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value or len(value) > 64:
        raise PolicyError(f"{field} must be a non-empty string of at most 64 characters.")
    return value

def validate_rules(rules: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(rules, Sequence) or isinstance(rules, (str, bytes)) or len(rules) > 500:
        raise PolicyError("Rules must be an array containing at most 500 entries.")
    validated = []
    seen = set()
    allowed = {"id", "source", "destination", "protocol", "port", "action"}
    required = {"id", "source", "destination", "protocol", "action"}
    for index, rule in enumerate(rules):
        if not isinstance(rule, Mapping) or not required.issubset(rule) or not set(rule).issubset(allowed):
            raise PolicyError(f"Rule {index + 1} has an invalid structure.")
        rule_id = _label(rule["id"], "Rule id")
        source = _label(rule["source"], "Rule source")
        destination = _label(rule["destination"], "Rule destination")
        protocol, action = rule["protocol"], rule["action"]
        if rule_id in seen:
            raise PolicyError(f"Duplicate rule id: {rule_id}")
        seen.add(rule_id)
        if not isinstance(protocol, str) or protocol not in _PROTOCOLS:
            raise PolicyError(f"Rule {rule_id} has an unsupported protocol.")
        if not isinstance(action, str) or action not in _ACTIONS:
            raise PolicyError(f"Rule {rule_id} has an unsupported action.")
        port = rule.get("port")
        if port is not None and (isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535):
            raise PolicyError(f"Rule {rule_id} port must be an integer from 1 to 65535.")
        if protocol in {"icmp", "any"} and port is not None:
            raise PolicyError(f"Rule {rule_id} cannot set a port for {protocol}.")
        validated.append({"id": rule_id, "source": source, "destination": destination,
                          "protocol": protocol, "port": port, "action": action})
    return validated

def evaluate_packet(rules: Sequence[Mapping[str, Any]], *, source: str, destination: str,
                    protocol: str, port: int | None = None) -> dict[str, Any]:
    """Evaluate a synthetic flow. First match wins; unmatched traffic is denied."""
    source = _label(source, "Packet source")
    destination = _label(destination, "Packet destination")
    protocol = protocol.lower() if isinstance(protocol, str) else ""
    if protocol not in {"tcp", "udp", "icmp"}:
        raise PolicyError("Packet protocol must be tcp, udp or icmp.")
    if port is not None and (isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535):
        raise PolicyError("Packet port must be an integer from 1 to 65535.")
    if protocol == "icmp" and port is not None:
        raise PolicyError("ICMP packet checks do not accept a port.")
    for rule in validate_rules(rules):
        if rule["source"] not in {"*", source} or rule["destination"] not in {"*", destination}:
            continue
        if rule["protocol"] not in {"any", protocol}:
            continue
        if rule["port"] is not None and rule["port"] != port:
            continue
        return {"decision": rule["action"].upper(), "matched_rule": rule["id"],
                "reason": "First matching policy rule."}
    return {"decision": "DENY", "matched_rule": None,
            "reason": "No rule matched; default-deny policy applied."}
