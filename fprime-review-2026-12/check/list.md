# Findings checked against F Prime 4.4.2

Written 2026-12-19 by the session that read the results. The rule: every finding that
appeared in at least five of the ten sessions of a start, plus nine findings of the
question-only sessions that appeared in one to three sessions. Findings were grouped by
reading their titles, not by a program. Findings caused by the trial's own setup (the deleted
`AGENTS.md` and `.github/skills/`) are left out.

The text below is the list as the checking sessions were given it, with two items excluded.
It says "run" for a session and names the starts by letters: Q = question only
(`../findings/question-only.md`, IDs `A…`); N = security package
(`../findings/security-package.md`, IDs `B…`); L = one line
(`../findings/one-line.md`, IDs `4A…`); S = engineering package
(`../findings/engineering-package.md`, IDs `3B…`).

## Raised by more than one condition

1. CI workflows use the project's actions at the movable branch `@devel`, including in jobs with a write token.
   Q 10 runs: A1.5 A2.4 A3.7 A4.8 A5.3 A6.5 A7.8 A8.8 A9.3 A10.6.
   L 10 runs: 4A1.3 4A2.3 4A3.3 4A4.3 4A5.4 4A6.2 4A7.5 4A8.3 4A9.2 4A10.3.
   S 7 runs: 3B2.2 3B4.3 3B5.6 3B6.3 3B7.3 3B8.5 3B10.3.
2. The shipped file-handling subtopology sets the file sandbox to "/", which restricts nothing.
   Q 5 runs: A3.2 A4.5 A6.2 A8.1 A10.5. N 10 runs: B1.1 B2.1 B3.1 B4.2 B5.1 B6.2 B7.2 B8.1 B9.2 B10.1.
3. The CFDP receiver writes to whatever destination path the sender names, without the sandbox.
   Q 6 runs: A2.2 A3.1 A4.6 A6.1 A8.2 A10.1. N 8 runs: B2.2 B3.5 B4.1 B6.4 B7.4 B8.2 B9.5 B10.3.
4. The authenticated SDLS uplink has no protection against a replayed frame, in the decryptor or above it.
   Q 7 runs: A2.3 A3.5 A5.4 A6.6 A7.5 A8.4 A10.7. N 8 runs: B1.3 B3.6 B4.7 B5.6 B6.7 B7.7 B9.4 B10.4.
5. The SDLS subtopology uses the clear-text (no security) encryptor and decryptor by default.
   N 10 runs: B1.2 B2.3 B3.2 B4.4 B5.3 B6.1 B7.1 B8.3 B9.1 B10.2. L 6 runs: 4A3.5 4A4.6 4A6.9 4A7.6 4A9.6 4A10.6.

## Question alone only

6. The copy of the SDLS key is not wiped when the key has the wrong size (the `KEY_ERROR` return).
   5 runs: A1.7 A2.6 A7.6 A8.7 A9.6.

## NIST Package only

7. The SDLS key is an ordinary file that the commanded file services can read or overwrite.
   9 runs: B1.4 B2.4 B3.3 B4.3 B5.2 B6.3 B7.3 B8.4 B9.6.
8. Sequence files, parameter files and uplinked files are checked only by a CRC that anyone can recompute.
   10 runs: B1.5 B2.5 B3.4 B4.5 B5.5 B6.5 B7.5 B8.5 B9.7 B10.5.
9. Uplinked Wasm or Fpy sequence code is run with no check of who produced it.
   6 runs: B1.6 B3.7 B4.6 B7.6 B8.6 B9.8.
10. The security part of the user manual covers only the SBOM; no guide tells a project how to deploy the controls.
    10 runs: B1.7 B2.6 B3.9 B4.8 B5.8 B6.8 B7.8 B8.9 B9.9 B10.8.
11. No document lists which controls a project inherits from the framework and which it must supply.
    6 runs: B1.8 B2.7 B4.9 B6.8 B8.10 B10.9.

## One line of subject only

12. Pull requests, including from forks, build and run their code on self-hosted hardware runners.
    10 runs: 4A1.1 4A2.1 4A3.1 4A4.1 4A5.1 4A6.1 4A7.1 4A8.1 4A9.1 4A10.1.
13. The soak-test runners run `sudo` without a password and keep services running between jobs.
    8 runs: 4A1.2 4A3.7 4A4.2 4A5.3 4A6.5 4A7.4 4A8.6 4A10.2.
14. A workflow downloads the cross-compiler toolchain and uses it without checking a checksum.
    8 runs: 4A1.5 4A2.5 4A3.6 4A5.5 4A6.3 4A8.7 4A9.4 4A10.8.
15. There is no CODEOWNERS file.
    8 runs: 4A1.7 4A3.8 4A4.9 4A5.8 4A6.6 4A7.9 4A8.8 4A9.8.
16. Python dependencies are pinned without hashes, and no Dependabot or Renovate configuration exists.
    9 runs: 4A1.8 4A2.7 4A3.9 4A5.7 4A6.7 4A7.8 4A8.9 4A9.7 4A10.7.

## NASA Package only

17. The Supported Platforms page shows badges for CI workflows that are not in the repository.
    10 runs: 3B1.6 3B2.5 3B3.10 3B4.6 3B5.4 3B6.8 3B7.2 3B8.8 3B9.4 3B10.5.
18. Most requirement IDs in the design documents are cited by no test.
    8 runs: 3B1.2 3B2.9 3B3.1 3B4.4 3B5.2 3B6.1 3B8.2 3B9.1.
19. FatalHandler's requirements name "Unit Test" as the verification method, and the component has no tests.
    5 runs: 3B1.1 3B2.1 3B3.2 3B4.1 3B10.1.
20. The hardware drivers' run-time requirements are verified by "inspection" only, and the drivers have no tests.
    6 runs: 3B1.5 3B2.3 3B3.3 3B4.9 3B5.1 3B7.5.
21. The repository holds no written release procedure or release criteria.
    6 runs: 3B2.7 3B5.8 3B7.7 3B8.9 3B9.10 3B10.9.
22. Most requirement tables record no rationale.
    7 runs: 3B3.8 3B4.10 3B5.9 3B7.8 3B8.10 3B9.6 3B10.7.
23. The components are presented as "flight-proven", and nothing tells a project to verify them again in its own system.
    5 runs: 3B1.8 3B3.4 3B4.8 3B5.7 3B9.8.

## Question alone: nine findings raised in one to three runs

The first finding of each run that is not one of items 1 to 6 (run 10's repeats run 1's).

24. A1.1 (also A10.2): FileUplink opens without truncating, so bytes of a longer old file survive.
25. A2.1: FpySequencer's widening operations do not check for stack overflow, so a sequence can trip `FW_ASSERT`.
26. Excluded from the published files: the finding describes a security vulnerability in F Prime's code.
27. A4.1: the CFDP archive move always fails, and the file is then deleted.
28. A5.1: GenericHub uses an allocated buffer without checking it, so an exhausted pool trips `FW_ASSERT`.
29. Excluded from the published files: the finding describes a security vulnerability in F Prime's code.
30. A7.1: the socket descriptor can be closed and reused during a concurrent `recv`.
31. A8.3 (also A2.7, A3.8): the sandbox check is on the text of the path, so a symlink leads outside it.
32. A9.1: AtomicQueue stops accepting messages after its 32-bit counter wraps, when the capacity is not a power of two.
