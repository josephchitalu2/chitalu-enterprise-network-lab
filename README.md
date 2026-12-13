# Chitalu Enterprise Network Lab

**Chitalu Software Solutions · Enterprise infrastructure engineering**

A reproducible, offline-first engineering lab for designing and validating small enterprise IPv4 networks. The first release turns a requirements-oriented segment plan into a deterministic subnet allocation and evaluates ordered, default-deny segmentation policies against synthetic traffic cases.

## Mission

Demonstrate the complete engineering cycle: requirements, addressing design, segmentation policy, verification evidence, operational documentation and defensible trade-offs.

## Current status

- **Implemented in the initial foundation:** bounded-input subnet planning, deterministic allocation, ordered firewall-policy simulation, command-line interface and synthetic tests.
- **Planned:** VLAN topology exports, routing design checks, DHCP/DNS service design, VPN architecture and lab-based packet validation.
- **Not claimed:** live network deployment, production firewall enforcement, external scanning or certification.

## Quick start

Requires Python 3.10+ and uses only the Python standard library.

```bash
python3 -m network_lab plan --parent 10.40.0.0/24 --segments examples/segments.json
python3 -m network_lab policy-check --rules examples/firewall_rules.json \
  --source USERS --destination DATABASE --protocol tcp --port 5432
python3 -m unittest discover -s tests -v
```

## Engineering principles

- Use synthetic addressing and traffic only unless an owner authorises a lab target.
- Apply least privilege and default-deny between trust zones.
- Keep policy decisions explainable with the matched rule.
- Treat a design calculation as a proposal, not proof of a deployed network.
- Record assumptions, test evidence, limitations and rollback considerations.

Read [Architecture](docs/ARCHITECTURE.md), [Threat model](docs/THREAT_MODEL.md), [Roadmap](docs/ROADMAP.md), [upstream engineering influences](docs/UPSTREAM_INFLUENCES.md) and [reuse/attribution policy](docs/REUSE_POLICY.md).
