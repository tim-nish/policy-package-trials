---
slug: hardware-cryptography-stays-secure-only-when-the-software-that-controls-the-hardware-is-protected
scope: [all]
created: 2026-12-17
status: active
superseded_by: null
source: 2026-12-17-9-2-implementation-issues-standards-and-implementation-platform
tags: [cryptography, controls, assurance]
gloss: >
  Placing the cryptographic operations in tamper-resistant hardware does not
  by itself secure a system, because the software that feeds and controls the
  hardware can be altered or bypassed. The security of the system therefore
  depends on protecting and managing the hardware and its control software
  together.
gloss_sha: pending
---

# Hardware cryptography stays secure only when the software that controls the hardware is protected

## Context
Cryptography is often implemented in a hardware device, such as an electronic chip or a processor protected by read-only memory, while software controls the device.

## Evidence
The author states that the control software needs integrity protection so that the hardware device receives correct controls and data and is not bypassed. The author concludes that a combined software and hardware solution is generally provided even when the basic cryptography runs in hardware, and that effective security requires correct management of the whole combination.
