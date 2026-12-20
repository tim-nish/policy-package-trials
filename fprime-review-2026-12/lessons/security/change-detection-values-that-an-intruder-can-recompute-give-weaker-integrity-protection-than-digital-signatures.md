---
slug: change-detection-values-that-an-intruder-can-recompute-give-weaker-integrity-protection-than-digital-signatures
scope: [all]
created: 2026-12-17
status: active
superseded_by: null
source: 2026-12-17-7-3-3-monitoring-methods-and-tools
tags: [operations, controls, assurance]
gloss: >
  Where tampering by an intruder is a concern, a value that only the
  legitimate signer can produce protects integrity better than a value that
  anyone can recompute.
gloss_sha: pending
---

# Change-detection values that an intruder can recompute give weaker integrity protection than digital signatures

## Context
Verifying that files on a system have not been altered, using values computed from file contents.

## Evidence
A checksum on programs detects malicious code and accidental changes, but an intruder can covertly replace a checksum, while a digital signature guards against more than accidental changes.
