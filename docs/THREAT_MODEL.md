# Threat model

## Assets

- Integrity of the addressing plan and segmentation policy.
- Availability and predictable resource use of the CLI.
- Confidentiality of any future network diagrams or operational data.

## Trust boundaries

All CLI JSON files are untrusted inputs. The current tool only processes local offline files and synthetic segment labels. It does not ingest packet captures or contact remote hosts.

## Controls

- Input files are limited to 1 MiB, required to be regular files and rejected when symbolic links.
- JSON container nesting is limited to 64 levels, checked before parsing so deep input cannot exhaust the interpreter stack.
- Segment and rule counts and numeric fields are bounded.
- IPv4 allocation rejects duplicates and parent exhaustion; subnet alignment prevents overlapping allocations.
- Policy parsing rejects invalid structures, actions and protocols.
- No-match policy outcome is DENY.
- CI runs unit tests and secret scanning.

## Residual risks and exclusions

The simulator is not a firewall and cannot prove the security of a configured network. It does not model connection state, NAT, routing, fragmentation, vendor rule precedence, DNS rebinding or application-layer behaviour. Network scanning is out of scope until an owner supplies an authorised target and explicit test plan. Do not publish real network diagrams, credentials or packet captures.
