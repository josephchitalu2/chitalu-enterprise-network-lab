# Architecture

## System boundary

The first release is a pure-Python, offline design tool. It does not open sockets, discover hosts, configure routers or enforce firewall rules.

```text
Requirements JSON -> IPv4 planner -> subnet plan JSON
Policy JSON + synthetic flow -> first-match evaluator -> decision + matched rule
```

## Address planning

The planner accepts a parent IPv4 network and named host requirements. It allocates the largest requirement first, aligns each subnet on its natural boundary, rejects overflow and returns gateway, usable range, broadcast, capacity and spare capacity. Output order matches the input order.

The first usable address is a planning convention for the gateway, not a universal deployment rule. DHCP pools, reserved addresses, HA gateways, IPv6 and vendor-specific behaviour require separate design.

## Segmentation policy

Rules are evaluated in order. The first match decides ALLOW or DENY. A flow that matches no rule is denied. The simulator operates on segment labels and protocol/port metadata, not real packet headers or stateful firewall connections.

## Extension contracts

Future modules should consume the same plan and policy data. Proposed additions: VLAN allocation, routing reachability, DHCP/DNS design, site-to-site VPN and packet-capture validation in an authorised isolated lab.
