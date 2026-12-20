---
slug: a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
scope: [all]
created: 2026-12-17
status: active
superseded_by: null
source: 2026-12-17-9-1-uses-of-cryptography-data-encryption-and-integrity
tags: [cryptography, controls]
gloss: >
  Protection against accidental corruption and protection against a deliberate
  adversary are different requirements, and a check that needs no secret meets
  only the first.
gloss_sha: pending
---

# A check value that an attacker can recompute detects accidental changes and misses deliberate tampering

## Context
Data travels over communication lines and is checked with error detection codes such as parity bits, which anyone can compute.

## Evidence
An attacker who intercepts and modifies a message can also replace the error detection code of the message, while a cryptographic check cannot be recomputed without the key and detects both kinds of modification.
