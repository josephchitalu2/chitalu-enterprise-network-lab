"""Offline network design command-line interface."""
from __future__ import annotations
import argparse
import json
import os
import stat
import sys
from pathlib import Path
from typing import Any
from .planner import plan_subnets
from .policy import evaluate_packet

MAX_JSON_BYTES = 1_048_576

def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result

def _reject_json_constant(value: str):
    raise ValueError(f"Non-standard JSON constant is not allowed: {value}")

def load_json(path_text: str) -> Any:
    path = Path(path_text)
    if path.is_symlink():
        raise ValueError("Input JSON must not be a symbolic link.")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("Input JSON must be a regular file.")
        if before.st_size > MAX_JSON_BYTES:
            raise ValueError("Input JSON exceeds the 1 MiB limit.")
        chunks, total = [], 0
        while True:
            chunk = os.read(fd, min(65536, MAX_JSON_BYTES + 1 - total))
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_JSON_BYTES:
                raise ValueError("Input JSON exceeds the 1 MiB limit.")
            chunks.append(chunk)
        after = os.fstat(fd)
        before_id = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
        after_id = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        if before_id != after_id:
            raise ValueError("Input JSON changed while being read.")
        return json.loads(b"".join(chunks).decode("utf-8"), object_pairs_hook=_reject_duplicate_keys, parse_constant=_reject_json_constant)
    finally:
        os.close(fd)

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="network-lab", description="Offline enterprise network design tools.")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan", help="allocate subnets from a parent IPv4 CIDR")
    plan.add_argument("--parent", required=True)
    plan.add_argument("--segments", required=True, help="JSON array of name and hosts requirements")
    policy = sub.add_parser("policy-check", help="evaluate one synthetic flow against ordered rules")
    policy.add_argument("--rules", required=True, help="JSON array of policy rules")
    policy.add_argument("--source", required=True)
    policy.add_argument("--destination", required=True)
    policy.add_argument("--protocol", required=True, choices=("tcp", "udp", "icmp"))
    policy.add_argument("--port", type=int)
    return parser

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "plan":
            result = {"parent": args.parent,
                      "allocation_strategy": "largest requirement first; output order preserved",
                      "segments": plan_subnets(args.parent, load_json(args.segments))}
        else:
            result = evaluate_packet(load_json(args.rules), source=args.source,
                                     destination=args.destination, protocol=args.protocol, port=args.port)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
