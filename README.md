# Chitalu Enterprise Network Lab

**Chitalu Software Solutions · Enterprise infrastructure engineering**

A reproducible, offline-first engineering lab for designing and validating small enterprise IPv4 networks. The first release turns a requirements-oriented segment plan into a deterministic subnet allocation and evaluates ordered, default-deny segmentation policies against synthetic traffic cases.

## Mission

Demonstrate the complete engineering cycle: requirements, addressing design, segmentation policy, verification evidence, operational documentation and defensible trade-offs.

## Delivery status

The executable foundation is currently available on [draft PR #1](https://github.com/josephchitalu2/chitalu-enterprise-network-lab/pull/1) and is awaiting owner review. The default `main` branch is only the initial project landing page; do not treat the feature-branch implementation as released until the PR is merged.

The planned first release is an offline subnet planner and ordered segmentation-policy simulator. It does not configure or scan real networks.

## Review the implementation

The working CLI and tests are in the feature branch for [draft PR #1](https://github.com/josephchitalu2/chitalu-enterprise-network-lab/pull/1). In an existing clone, inspect and run its checks with:

```bash
gh pr checkout 1
bash scripts/check.sh
```

The implementation is not on `main` until the owner reviews and merges the PR. After that, the README quick-start commands and architecture documentation will be available from the default branch.

## Engineering principles

- Use synthetic addressing and traffic only unless an owner authorises a lab target.
- Apply least privilege and default-deny between trust zones.
- Keep policy decisions explainable with the matched rule.
- Treat a design calculation as a proposal, not proof of a deployed network.
- Record assumptions, test evidence, limitations and rollback considerations.

