---
slug: where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection
scope: [all]
created: 2026-12-17
status: active
superseded_by: null
source: 2026-12-17-9-3-interdependencies
tags: [cryptography, controls, assurance]
gloss: >
  When physical protection is not available, a logical control that isolates
  the software and the keys from the rest of the system can take its place.
gloss_sha: pending
---

# Where physical protection of a host is infeasible, logical isolation of software gives equivalent protection

## Context
Cryptographic software is embedded in a host system that cannot be given extensive physical protection.

## Evidence
The author states that logical access control can isolate the cryptographic software and protect the software from tampering. Logical access control also guards the keys from replacement or disclosure, which gives the equivalent of physical protection.
