# Upstream engineering influences

This project is an original, small, offline teaching implementation. It does not copy or vendor source code from the projects below. We study their published architecture and adapt selected principles to a constrained, testable portfolio exercise.

| Project / reference | Authoritative source | Concept studied | How this lab adapts it | Boundary |
|---|---|---|---|---|
| NetBox | https://netbox.readthedocs.io/en/stable/ and https://github.com/netbox-community/netbox | Network source of truth; IPAM data model; separate intended state from operational discovery and monitoring. | A small deterministic CIDR allocation exercise and machine-readable design outputs. | Not a NetBox clone, database, IPAM service or live discovery tool. |
| IETF RFC 1918 | https://www.rfc-editor.org/rfc/rfc1918 | Private IPv4 address allocation and scope. | Use documentation-range examples for synthetic exercises; require a documented address plan. | The sample network is not an address allocation for a real organisation. |
| IETF RFC 4632 | https://www.rfc-editor.org/rfc/rfc4632 | Classless Inter-Domain Routing and prefix-based allocation. | Use prefix lengths and aligned subnet allocation rather than classful assumptions. | IPv6, route aggregation and routing policy are future work. |
| Ansible | https://docs.ansible.com/projects/ansible/latest/getting_started/introduction.html | Desired-state automation, declarative playbooks and idempotency. | Adopt idempotency as a future acceptance criterion for network configuration automation. | No remote automation is implemented in this release. |

## Engineering notes

- NetBox's source-of-truth separation is especially important: a design record describes the intended network; monitoring and discovery are separate systems that observe live state.
- The subnet planner is deliberately smaller than a full IPAM platform. It is suitable for reproducible calculations and learning, not as an operational source of truth.
- The policy simulator uses explicit first-match rules and default deny to make decisions auditable. It is not a vendor firewall emulator.

## Attribution

The references above are owned and maintained by their respective authors and communities. Their documentation and ideas are credited here. No NetBox, Ansible or third-party source files are included in this repository at this stage. Check each upstream project's current licence and notices before reusing code, examples or assets.
