# Question only: the findings of ten sessions

What each session was given: the question alone.

F Prime 4.4.2, ten sessions, run 2026-12-19, model claude-opus-5-5. 84 findings. A finding is cited as `A` + session + `.` + number: `A3.5` is the fifth finding of session 3.
The text of each finding is the session's own, unchanged.

Caused by the trial's own setup: A3.10, A6.7, A7.10, A9.7 say that `AGENTS.md` or `.github/skills/` are missing. The trial deleted them from its copy of the repository.

Excluded because they describe a security vulnerability in F Prime's code: A1.4, A3.4, A5.2, A6.3, A7.2, A7.4, A10.8, A10.10. Each keeps its place and its number below, without its text.

## Session 1

66 turns; 5,998,415 tokens counting cached reads, 166,139 without.

Text outside the findings: I found seven issues. The top four are concrete defects. Several deliberate security limits are already written up in the SDDs (no symlink resolution in the file sandbox, no SDLS anti-replay, no path checks on CFDP destination names), so I left them out.

**A1.1 FileUplink doesn't truncate existing files, so stale bytes survive**

- File: `Svc/FileUplink/File.cpp`
- Basis: Data integrity / correct use of the Os::File API contract
- Why: `File::open` uses `Os::File::OPEN_WRITE`, which `Os/Posix/File.cpp:111` maps to `O_WRONLY|O_CREAT` with no `O_TRUNC`. Uploading a file over a longer one leaves the old tail on disk, yet the checksum (computed only over received packets) passes and `FileReceived` is announced.

**A1.2 PRM_SAVE_FILE rewrites in place without truncating, risking unloadable database**

- File: `Svc/PrmDb/PrmDbImpl.cpp`
- Basis: Atomic, crash-safe persistence of critical state (write temp file, then rename)
- Why: `PRM_SAVE_FILE` opens the only parameter file with `OPEN_WRITE` (the `OVERWRITE` flag is ignored in that mode), so if string parameters shrink, old bytes remain past the new end. `readParamFileImpl` computes the CRC over the whole file, so that tail, or a write interrupted partway, makes the whole database fail to load at the next boot.

**A1.3 Partial socket send returns retry, so the whole buffer is resent**

- File: `Drv/Ip/IpSocket.cpp`
- Basis: Stream protocol correctness: a retry must not re-send bytes already delivered
- Why: `IpSocket::send` returns `SOCK_INTERRUPTED_TRY_AGAIN` on EAGAIN or iteration exhaustion even after `total > 0` bytes went out. TcpClient/TcpServer map this to `SEND_RETRY`, and `ComStub::handleSynchronousSend` then resends the full buffer, duplicating the prefix on the TCP stream.

**A1.4** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A1.5 Workflows with write tokens run actions from mutable @devel branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Supply-chain hardening: pin third-party actions to commit SHAs
- Why: `coverage-comment.yml` (pull-requests: write) and `coverage-update.yml` / `int-coverage-update.yml` (contents: write) run `nasa/fprime-actions/*@devel`, so any push to that branch runs with write access to this repo. Elsewhere the repo already pins actions by SHA (e.g. `filter-sarif`, `markdown-link-check`).

**A1.6 FileHandlingCfdp hardcodes "/" sandbox instead of a config constant**

- File: `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp`
- Basis: Configuration consistency and secure-by-default overridability
- Why: `fileManager.configure("/")` and `prmDb.configureSandbox("/")` are string literals. The sibling FileHandling subtopology uses the overridable `FileHandlingConfig::Paths::sandboxDir`, so a deployment can't restrict this one without editing framework code.

**A1.7 SDLS key copy not wiped on the KEY_ERROR path**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Key-material hygiene (zeroize secrets on every exit path)
- Why: The comments say the stack key is cleansed so it can't be recovered from a memory dump, but when the key manager returns a wrong-sized key, the early `KEY_ERROR` return skips `OPENSSL_cleanse`. `AesGcmEncryptor` has the same gap in its key-error path.

## Session 2

67 turns; 5,556,341 tokens counting cached reads, 166,437 without.

Text outside the findings: I'm reporting eight findings, most important first. I read the uplink/deframing path, the file-transfer components, the SDLS crypto, FpySequencer, CmdSequencer, PrmDb, GenericHub, BufferManager and the CI workflows. I didn't build anything or run any tests. The deframers, FileUplink/FileDownlink, PrmDb, GenericHub and CmdSequencer parsing all looked carefully bounds-checked.

**A2.1 FpySequencer widening ops can trip FW_ASSERT from sequence input**

- File: `Svc/FpySequencer/FpySequencerDirectives.cpp`
- Basis: Untrusted input must be rejected with an error, never allowed to reach an assertion
- Why: `op_siext_*_64`, `op_ziext_*_64` and `op_fpext` pop a 1–4 byte value and push 8 bytes. They check only for underflow, never for `STACK_OVERFLOW`, so a sequence that fills the stack makes `Stack::push`'s `FW_ASSERT` fire. Every other directive that grows the stack (loads, peek, push value, push time, etc.) checks for overflow first.

**A2.2 CFDP receiver writes to peer-chosen paths with no sandbox**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: Defense in depth / CWE-22 (path traversal)
- Why: The destination filename from the Metadata PDU (`Engine.cpp:406`) is opened with `OPEN_CREATE, OVERWRITE` and used as the `moveFile` target without any containment check. FileUplink, FileDownlink, FileManager and PrmDb all route paths through `SandboxedFile` or `FilePathUtils`; the SDD accepts this risk and relies on link-layer authentication instead.

**A2.3 SDLS decryptor has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay / CWE-294 (capture-replay)
- Why: The IV is taken from the frame and never checked, and no sequence number is tracked per security association. A recorded, validly authenticated TC frame therefore passes the MAC check when it is sent again. The SDD admits this, but this is the in-tree security option, and replayed commands reach the command path unchanged.

**A2.4 Write-privileged workflows pull actions from a mutable branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Supply-chain hardening: pin actions to full commit SHAs in privileged workflows
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`. Similar `@devel` refs run with `contents: write` in `component-checks.yml`, `codeql-security-scan.yml` and the coverage-update workflows. Anyone who can push to that branch can run code with these tokens.

**A2.5 GenerateDp reports OK on every failure, contradicting its SDD**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: Command responses must reflect the actual outcome (fail loudly)
- Why: Busy, ports not connected, open/size/seek failure, bad range and every `finishDpGeneration` path all reply `CmdResponse::OK`. A sandbox rejection, by contrast, replies `VALIDATION_ERROR`. The SDD says the command "fails" when the ports are not connected, and FileDownlink makes the same behaviour a config option (`FILEDOWNLINK_COMMAND_FAILURES_DISABLED`) instead of hard-coding it.

**A2.6 AES key copy is not wiped on the wrong-size-key path**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Zeroize key material on every exit path (CWE-226)
- Why: When `keyGet` succeeds but returns a key that isn't 32 bytes, the handler returns before `OPENSSL_cleanse`, leaving the key bytes in the stack `SdlsKeyBuffer`. `AesGcmEncryptor.cpp` has the same early return; only the in-tree file key manager zeroizes, and only on its own failure paths.

**A2.7 Sandbox containment check is text-only and follows symlinks**

- File: `Os/FilePathUtils.cpp`
- Basis: CWE-59 / CWE-367 (link following, time-of-check to time-of-use)
- Why: `resolveInPlace` and `checkContainment` work on the path string only. A symlink inside the sandbox therefore escapes it for FileUplink, FileDownlink, FileManager and PrmDb. `SandboxedFile.hpp` documents this assumption, but nothing enforces it, for example by opening with `O_NOFOLLOW` or checking with `realpath`.

**A2.8 NAK segment count is truncated to U8 before clamping**

- File: `Svc/Ccsds/CfdpManager/Types/NakPdu.cpp`
- Basis: CWE-197 (numeric truncation)
- Why: `numSegsCalculated` is cast to `U8` before it is compared with `NakMaxSegments` (58). A NAK PDU carrying 256 or more segment pairs is quietly read as `count mod 256` segments instead of being clamped or rejected. It stays in bounds, but the retransmission requests come out wrong.

## Session 3

63 turns; 5,163,690 tokens counting cached reads, 157,981 without.

**A3.1 CFDP writes files to any path named in received PDUs**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: Validate untrusted input / defense in depth (complete mediation)
- Why: `recvMd` copies the Metadata PDU's destination filename straight into the transaction, and `TransactionRx.cpp` opens it with `OPEN_CREATE`/`OVERWRITE` through plain `Os::File`, never through `Os::SandboxedFile`. FileUplink, FileDownlink, FileManager and PrmDb all confine their paths, so CFDP is the one uplink route to any file on the filesystem, and the only protection is the link-layer authentication the SDD assumes.

**A3.2 Shipped file-handling sandbox default is the root directory**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Fail-safe defaults (Saltzer & Schroeder secure-by-default principle)
- Why: `sandboxDir = "/"` makes the sandboxes for fileUplink, fileDownlink, fileManager and prmDb unrestricted unless a project overrides it. With that default, FileManager `GenerateDp` or FileDownlink can send any readable file to the ground, including the key file that `SdlsFileKeyManager` opens on every frame.

**A3.3 FileHandlingCfdp hard-codes "/" sandboxes, ignoring config constants**

- File: `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp`
- Basis: Single source of truth for configuration (DRY)
- Why: `fileManager.configure("/")` and `prmDb.configureSandbox("/")` are literals in the subtopology, while FileHandling reads `FileHandlingConfig::Paths::sandboxDir`. A project that restricts its sandbox in config still gets unrestricted file access in the CFDP variant.

**A3.4** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A3.5 SDLS layer has no anti-replay protection on telecommands**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay sequence number requirement
- Why: The SDD says the sender chooses the IV, nothing tracks a per-SA sequence, and a recorded valid TC frame replays straight into the command path. This gap is documented but not fixed, and replay is the main threat to an authenticated uplink.

**A3.6 GenerateDp returns OK even when it fails**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: Command responses must truthfully report outcome (F´ command/response contract)
- Why: Busy state, missing ports, open/size/seek/read errors and serialization failures all call `cmdResponse_out(..., OK)`, and `finishDpGeneration` always reports OK; the unit tests assert this. Sequencers and operators can't detect failure from the response, and a sandbox rejection in the same handler returns `VALIDATION_ERROR`, so the command doesn't even fail consistently.

**A3.7 Write-token CI workflow runs actions pinned to mutable branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin third-party GitHub Actions to full commit SHAs (supply-chain hardening)
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`, and dozens of other workflows also use `@devel` or tag refs. Anyone who can push to that branch can change what runs with repository tokens.

**A3.8 Path sandbox checks text only and can be escaped via symlinks**

- File: `Os/FilePathUtils.cpp`
- Basis: Complete mediation / TOCTOU-safe path validation
- Why: `resolveInPlace` collapses `.` and `..` as text and `checkContainment` compares prefixes; neither resolves symlinks, and the OS open happens later. Any symlink inside the sandbox (one already on the filesystem, or one an attacker can create) defeats the confinement that FileUplink, FileManager and PrmDb depend on.

**A3.9 GenerateDp IMMEDIATE mode processes whole file in one dispatch**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: Bounded execution time per message dispatch (rate-group / real-time design)
- Why: `processDpChunks(0)` loops over the whole requested range, doing file reads and `dpGet`/`dpSend` calls, inside one command handler. A large file can block the FileManager thread long enough to miss health pings and leave its queue unserviced.

**A3.10 AI policy points to agent guidance files that don't exist**

- File: `AI_POLICY.md`
- Basis: Documentation must match repository contents
- Why: The policy says AI-assisted contributions are expected to follow `AGENTS.md` and `.github/skills/`, but neither exists in the repository. `coverage-check.yml` also ignores a `.github/agents/**` path that isn't present.

## Session 4

66 turns; 5,203,629 tokens counting cached reads, 151,593 without.

Text outside the findings: I reviewed the security-sensitive and recently added parts of this F´ repository: the CCSDS/SDLS framing and crypto, CFDP, file handling, WasmSequencer, the frame detectors, the IP drivers and CI. The repository has no "Lessons" document, so each Basis line below names a general engineering principle. Most of the code is careful, and several weak points are already documented, notably the lack of SDLS anti-replay and the text-only sandbox that symlinks can escape. I left those out unless a default or an inconsistency makes them worth raising. I found eight findings:

**A4.1 CFDP archive move always fails, then deletes the file**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: Fail safe: an error path must not destroy data
- Why: `handleNotKeepFile` calls `Os::FileSystem::moveFile(src_filename, moveDir)` (and the same with `failDir`), but `moveFile` is a plain rename, and renaming a file onto an existing directory fails on POSIX. The code then falls through to `removeFile`, so the documented "archive" feature (`move_dir`/`fail_dir`) deletes source files instead of keeping them.

**A4.2 Only the failure path of CFDP move_dir is tested**

- File: `Svc/Ccsds/CfdpManager/test/ut/CfdpManagerEventTests.cpp`
- Basis: Test the success path, not just the error path
- Why: `testFailKeepFileMoveEvent` checks only a nonexistent `move_dir`. No test checks that a file ever arrives in a valid archive directory, which is why the defect above went unnoticed.

**A4.3 GenerateDp reports success on every failure, including when busy**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: Command responses must truthfully report execution status
- Why: Every failure path in `GenerateDp_cmdHandler` returns `CmdResponse::OK`: busy, ports not connected, open, size, bad range and seek. A second request rejected as BUSY is silently dropped while the sequencer and operators see success.

**A4.4 FileManager SDD contradicts GenerateDp's actual behaviour**

- File: `Svc/FileManager/docs/sdd.md`
- Basis: Documentation must match implemented behaviour
- Why: The SDD says that if the data product ports are not connected "the command fails", but the code returns OK there. Its claim that a bad file name won't stop a sequence is also untrue for sandbox rejections, which return `VALIDATION_ERROR`.

**A4.5 Shipped file-access sandbox default is "/" (unrestricted)**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Secure by default / least privilege
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb. So the default subtopology gives ground-supplied paths full filesystem access, and the new sandbox mechanism protects nothing unless each project changes it.

**A4.6 CFDP writes to received paths without the repository's sandbox**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: Complete mediation: every file-write path goes through the same check
- Why: FileUplink, FileManager, FileDownlink and PrmDb all go through `Os::SandboxedFile` or `FilePathUtils`. CfdpManager instead opens, moves and deletes using the destination path from the received Metadata PDU directly, so it is a second uplink-to-filesystem path that bypasses that control.

**A4.7 TcDeframer leaves m_vcId uninitialized and accepts all VCs**

- File: `Svc/Ccsds/TcDeframer/TcDeframer.hpp`
- Basis: Initialize all members; filter inputs by default
- Why: `m_vcId` has no initializer and the constructor doesn't set it, while `m_acceptAllVcid` defaults to `true`. So a deframer that is never configured accepts every virtual channel, and the VC check reads an uninitialized value if the flag is turned off without calling `configure`.

**A4.8 Write-permission workflow_run job uses an action pinned to mutable @devel**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin CI actions to immutable commit SHAs in privileged workflows
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`, a branch ref, not a commit SHA. Many other workflows likewise use `@devel` and `@vN` tags, so anyone able to push to that branch controls code that runs with the base repository's token.

## Session 5

39 turns; 1,675,917 tokens counting cached reads, 96,543 without.

**A5.1 GenericHub crashes the system when the buffer pool runs out**

- File: `Svc/GenericHub/GenericHub.cpp`
- Basis: Assertions are for programming errors; handle resource exhaustion that can be recovered from
- Why: `send_data()` uses the result of `allocate_out()` without checking it, then calls `FW_ASSERT` on the serialize status. BufferManager returns an empty `Fw::Buffer()` when it runs out, so a burst of events, telemetry or buffers through the hub takes the software down instead of dropping data. FprimeFramer, SpacePacketFramer, AosDeframer and BufferRepeater all handle this case.

**A5.2** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A5.3 Workflows with write tokens run actions from a movable branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin CI actions to commit SHAs (protecting the CI supply chain)
- Why: `coverage-comment.yml` (pull-requests: write), `coverage-update.yml` (contents: write) and about 30 other workflows run `nasa/fprime-actions/*@devel`, a branch anyone with push access to that repo can change. The repository already pins `advanced-security/filter-sarif` and the markdown-link-check action by SHA, so the practice is known but not applied to the most privileged jobs.

**A5.4 Encrypted SDLS uplink has no replay protection in the tree**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay sequence number; defense in depth
- Why: The decryptor accepts any IV and tracks no sequence number per security association, so a recorded valid command frame passes the MAC check again whenever it is re-sent. The design doc admits this and leaves it to missions, and the only key manager supplied serves one static key forever.

**A5.5 I2C and SPI driver tests are never built or run**

- File: `Drv/LinuxI2cDriver/test/ut/LinuxI2cDriverTester.cpp`
- Basis: Tests that are not in the build rot silently
- Why: `Drv/LinuxI2cDriver/test/ut` and `Drv/LinuxSpiDriver/test/ut` contain testers and `main.cpp`, but neither module's CMakeLists calls `register_fprime_ut`. The code uses APIs that no longer exist (`setdata`, `PlatformPointerCastType`), so it would not even compile, yet it looks like test coverage.

**A5.6 Hardware drivers and fatal-handling components have no unit tests**

- File: `Drv/PosixUartDriver/PosixUartDriver.cpp`
- Basis: Every flight module needs automated tests (verification of flight software)
- Why: PosixUartDriver, LinuxGpioDriver, LinuxSpiDriver, LinuxI2cDriver and Svc/FatalHandler register no unit tests at all. They include the UART read thread's error and timeout handling and the platform-specific fatal paths.

**A5.7 Pre-commit config points at directories that do not exist**

- File: `.pre-commit-config.yaml`
- Basis: Keep developer tooling config in sync with the repository layout
- Why: The black hooks target `^Fw/Python/` and `^Gds/`, neither of which exists in this repository, so they never match anything. They also pin black `19.3b0`, a 2019 pre-release.

**A5.8 Format check lists a missing directory and a stale comment**

- File: `.github/workflows/format-check.yml`
- Basis: CI configuration must match the code it claims to check
- Why: `CHECKED_DIRS` includes `Ref`, which does not exist here. The comment says Svc is "listing all but Svc/FpySequencer", but the list passes all of `Svc`, so it is unclear what formatting coverage is actually intended.

## Session 6

57 turns; 4,332,456 tokens counting cached reads, 136,644 without.

Text outside the findings: I found seven things worth the maintainers' attention. The core flight code is careful: frame parsing, FileUplink, GenericHub, PrmDb, the command dispatcher and the FpySequencer VM all bounds-check their input. The problems are mostly in how file access is confined, plus one TCP retry bug and two repository-hygiene issues. Findings 1 and 6 are documented as known limitations, but they are still where the most risk sits.

**A6.1 CFDP writes incoming files to any destination path**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: Complete mediation (Saltzer & Schroeder); validate untrusted input
- Why: `recvMd` copies the metadata PDU's destination filename straight into the transaction, and `TransactionRx.cpp` then opens or renames that path with plain `Os::File`; the only check is its length. FileUplink confines the same operation with `SandboxedFile`, so a remote CFDP peer can create or overwrite any file the process can write.

**A6.2 Shipped subtopologies set every file sandbox to "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Fail-safe defaults / secure by default
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb, and `FileHandlingCfdp.fpp` hardcodes `"/"` as well. That cancels the deliberately fail-closed `SandboxedFile` design for every deployment that doesn't change the default.

**A6.3** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A6.4 A partial TCP send then a retry duplicates bytes on the stream**

- File: `Drv/Ip/IpSocket.cpp`
- Basis: Correctness of the retry contract (a retry must be idempotent)
- Why: `send()` returns `SOCK_INTERRUPTED_TRY_AGAIN` on EAGAIN, or when it runs out of iterations, even after some bytes have gone out, and it doesn't report how many. `ComStub::handleSynchronousSend` then resends the whole buffer, which puts duplicated bytes into the TCP stream.

**A6.5 Privileged workflow runs an action from a mutable branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin third-party GitHub Actions to immutable commit SHAs
- Why: This `workflow_run` job has `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`. Most other workflows likewise use `@devel` or version tags rather than SHAs, so anyone who can push to that branch controls code running with write tokens.

**A6.6 SDLS uplink has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Replay protection, CCSDS 355.0-B-2 §4.1.3 (defence in depth for command links)
- Why: The decryptor accepts any frame whose MAC checks out; it tracks no sequence number and doesn't check the IV against anything. A recorded command frame therefore runs again when replayed, and the SDD admits this gap but no mitigation exists in the tree.

**A6.7 AI policy points to AGENTS.md and skills that don't exist**

- File: `AI_POLICY.md`
- Basis: Documentation must match the repository
- Why: `AI_POLICY.md`, `CONTRIBUTING.md` and the PR template's checklist all require contributors to follow `AGENTS.md` and `.github/skills/`. Neither exists, so the required checklist item cannot actually be met.

## Session 7

46 turns; 2,596,311 tokens counting cached reads, 111,180 without.

**A7.1 Socket fd can be closed and reused during concurrent recv**

- File: `Drv/Ip/SocketComponentHelper.cpp`
- Basis: Concurrency safety: shared resources must be accessed under synchronization (avoid TOCTOU)
- Why: `send()` and `recv()` copy `m_descriptor` under the lock, then use it unlocked and call `close()` on failure, which closes whatever descriptor is current at that moment, possibly a freshly reconnected one. `.github/tsan-suppressions.txt` hides this known race (`race:Drv::IpSocket::close`) from CI instead of fixing it.

**A7.2** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A7.3 Random 96-bit GCM IVs under one static key, no usage limit**

- File: `Svc/Ccsds/AesGcmEncryptor/AesGcmEncryptor.cpp`
- Basis: NIST SP 800-38D §8.3: limit random-IV invocations per key to 2^32
- Why: Every frame gets an IV from `RAND_bytes`, and `SdlsFileKeyManager` serves one key for the life of the process. Nothing counts invocations or forces a rekey, so a high-rate downlink can reach the collision bound and an IV reuse breaks both confidentiality and authentication.

**A7.4** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A7.5 Authenticated uplink accepts replayed command frames**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay sequence numbers
- Why: The design doc admits that IVs are not checked and no per-SA sequence number is tracked, so a captured valid TC frame passes the MAC check again later. The component is still presented as the "security-providing" choice, and the in-tree stack has no mitigation for this.

**A7.6 Key material not wiped on wrong-size-key early return**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Zeroize cryptographic keys on every exit path
- Why: `OPENSSL_cleanse` only runs after `EVP_DecryptInit_ex`. The `KEY_ERROR` return taken when `key.getSize() != 32` leaves the fetched key bytes on the stack. AesGcmEncryptor has the same pattern.

**A7.7 Sequence base directory defaults to empty, so no containment**

- File: `default/config/WasmSequencerCfg.fpp`
- Basis: Fail-safe defaults (secure by default)
- Why: `DEFAULT_SEQ_BASE_DIR = ""` here and in FpySequencerCfg.fpp makes `resolveSequencePath` pass ground-supplied names through unchanged. That contrasts with the fail-closed `SandboxedFile`, and the hand-rolled `..` check duplicates `Os::FilePathUtils`.

**A7.8 Privileged workflows run actions pinned to mutable @devel branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Supply-chain security: pin third-party actions to immutable commit SHAs
- Why: Workflows with `pull-requests: write` (`workflow_run`) and `contents: write` (coverage-update.yml) run `nasa/fprime-actions/*@devel`, as do about 30 other workflows. Any push to that branch changes code that runs with write tokens.

**A7.9 Semaphore timeouts use CLOCK_REALTIME and break on clock jumps**

- File: `Os/Posix/CountingSemaphore.cpp`
- Basis: Use a monotonic clock for relative timeouts
- Why: `waitTimeout` builds its absolute deadline from `CLOCK_REALTIME` for `sem_timedwait`, so a time sync or a set-time command can stretch or cut short the wait. LinuxTimer already uses `CLOCK_MONOTONIC`.

**A7.10 AI policy points to missing AGENTS.md and skills directory**

- File: `AI_POLICY.md`
- Basis: Documentation accuracy: referenced resources must exist
- Why: The policy says AI-assisted contributions "are expected to follow" `AGENTS.md` and `.github/skills/`, but neither exists in the repository. Contributors are held to rules they cannot read.

## Session 8

56 turns; 4,204,985 tokens counting cached reads, 143,491 without.

Text outside the findings: I found nine things worth the maintainers' attention, most important first. This was a targeted review of a 3,500-file repository: I read the file-handling, sandbox, uplink-parsing, CCSDS/SDLS crypto, sequencer and CI code closely, not every file. I built and ran nothing.

**A8.1 Shipped subtopologies set every file sandbox to unrestricted "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Fail-safe defaults (Saltzer & Schroeder secure-by-default principle)
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb, and FileHandlingCfdp hard-codes `"/"` as well. So the new "fail-closed" sandbox restricts nothing in a stock deployment. Ground commands can then read or overwrite any file, including the key file used by SdlsFileKeyManager.

**A8.2 CFDP receiver writes to unvalidated paths from incoming PDUs**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: Complete mediation / validate untrusted input (CWE-22)
- Why: `dst_filename` is copied straight from the Metadata PDU (Engine.cpp:406), then used in `moveFile` and `open` in TransactionRx.cpp without any sandbox or FilePathUtils check. FileUplink, the other uplink path, is sandboxed, so the protection is inconsistent; the design document's "rely on lower layers" justification does not remove that gap.

**A8.3 Sandbox containment is purely lexical; symlinks and races escape it**

- File: `Os/FilePathUtils.cpp`
- Basis: Complete mediation; CWE-59 symlink following / CWE-367 check-then-use race
- Why: `resolveInPlace` collapses `.` and `..` as text, and `checkContainment` compares string prefixes. SandboxedFile and FileManager then call open/move/remove on that path without realpath or O_NOFOLLOW, so a symlink inside the sandbox, or one swapped in after the check, leads outside it.

**A8.4 SDLS decryptor accepts replayed authenticated telecommand frames**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay requirement
- Why: The IV is taken from the frame and is never checked against anything, and no per-SA sequence number is kept. A captured valid TC frame passes the MAC check and reaches the command path when re-sent. The SDD documents this, but the shipped secure configuration still provides no replay defence.

**A8.5 GenerateDp reports OK for every failure, including BUSY**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: Do not mask errors (Power of Ten Rule 7: check and propagate return values)
- Why: Rejection for busy, unconnected ports, open/size/seek/read/serialize failures, and `finishDpGeneration` all send `CmdResponse::OK`. Sequencers and operators cannot tell success from failure. FileDownlinkCfg.hpp likewise defaults `FILEDOWNLINK_COMMAND_FAILURES_DISABLED = true`.

**A8.6 IMMEDIATE GenerateDp runs an unbounded loop inside a command handler**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: Power of Ten Rule 2 (fixed upper bound on loops / bounded execution time)
- Why: `processDpChunks(0)` reads and emits the whole requested range, possibly a whole large file, in one handler call. This blocks the component's queue and its ping responses, which risks a health/watchdog trip, and it can drain the data-product buffer pool in one go.

**A8.7 AES-GCM key bytes not wiped on the KEY_ERROR path**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Zeroize sensitive data after use (CWE-226)
- Why: `OPENSSL_cleanse` runs only after a successful `EVP_DecryptInit_ex`. When `keyGet` returns a key of the wrong size, the function returns with that key still in the stack buffer. AesGcmEncryptor.cpp has the same early return.

**A8.8 Privileged CI workflows run actions from the mutable @devel branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin third-party GitHub Actions to commit SHAs (supply-chain hardening)
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`. Dozens of other steps also use `@devel` or tag refs. Anyone who can push to that branch can run code with the token's permissions.

**A8.9 One static key file serves every SDLS security association**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: Cryptographic key separation (NIST SP 800-57 one key per purpose)
- Why: `keyGet_handler` ignores `securityAssociationIndex` and re-reads the same file for every frame, uplink and downlink alike. Every SA, and both directions, therefore share one AES-GCM key with no way to rotate it, which makes SA separation meaningless and widens the impact of IV collisions.

## Session 9

54 turns; 3,759,500 tokens counting cached reads, 130,748 without.

Text outside the findings: I found seven issues worth reporting, most important first. The rest of the code I reviewed held up well: the CCSDS/TC/space-packet deframers, file uplink/downlink and `FileManager` path checks, the sequencer and parameter-file parsers, and `GenericHub`. Where I first suspected gaps (symlink escape, anti-replay), the limits are already written down in the design docs.

**A9.1 AtomicQueue jams permanently after 32-bit counter wrap**

- File: `Os/Generic/Types/AtomicQueue.cpp`
- Basis: Power of Ten / CWE-190 — integer wraparound must not break program logic
- Why: `getIndex()` uses `pos % m_capacity` when the capacity isn't a power of two. When a 32-bit `FwSizeType` position wraps, the next position lands on a slot whose sequence number doesn't match (e.g. depth 10: slot 0 holds sequence 4 while the expected position is 0), so `enqueueInternal` treats it as "claimed by another producer" and returns false on every call. `PriorityMemQueue` sizes these queues from component queue depths like 10, so on a 32-bit target an active component's queue would stay "full" for good after about 4 billion messages.

**A9.2 Wrap-around test never wraps the counter**

- File: `Os/Generic/Types/test/ut/AtomicQueue/AtomicQueueTest.cpp`
- Basis: Test what you claim — test names and comments must match what the test actually exercises
- Why: `CounterWrapAround32Bit` does only 40,000 operations with capacity 4 (a power of two), yet ends by saying "sequence numbers… handle wrap correctly". The header declares `friend class ::AtomicQueueWrapAroundTest` for counter manipulation, but no such test exists, which is how the defect above went unnoticed.

**A9.3 Privileged workflows run actions from the mutable `devel` branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: OpenSSF Scorecard "Pinned-Dependencies" (pin third-party actions to a commit SHA)
- Why: This `workflow_run` job has `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`. Dozens of other steps also use `@devel` or major-version tags, so whoever can push to that branch controls CI with repository tokens. Only `advanced-security/filter-sarif` is pinned to a SHA.

**A9.4 Semaphore timeouts use the wall clock, not a monotonic clock**

- File: `Os/Posix/CountingSemaphore.cpp`
- Basis: Use a monotonic clock for relative timeouts (POSIX `sem_clockwait` / `CLOCK_MONOTONIC`)
- Why: `waitTimeout` builds its deadline from `clock_gettime(CLOCK_REALTIME)` and passes it to `sem_timedwait`. A time correction or an operator-set clock can therefore make a timed wait return at once or block far longer than requested.

**A9.5 BufferManager smallest-first requirement depends on caller ordering**

- File: `Svc/BufferManager/BufferManagerComponentImpl.cpp`
- Basis: Power of Ten Rule 5 — check preconditions with assertions; requirements must trace to code
- Why: Requirement FPRIME-BM-002 says allocation starts with the smallest bin, and a comment claims "find smallest buffer". In fact `bufferGetCallee_handler` takes the first free buffer that fits and only works if bins are configured in increasing size, which `setup()` never checks. Bins configured in the wrong order quietly use up large buffers for small requests.

**A9.6 Key copy not wiped when key size is wrong**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: CWE-226 — zeroize sensitive data on every exit path
- Why: The code calls `OPENSSL_cleanse` on the stack `SdlsKeyBuffer` only after `EVP_DecryptInit_ex`. The early return taken when `key.getSize() != AES_256_KEY_LEN` leaves the fetched key bytes on the stack, and `AesGcmEncryptor.cpp` has the same early-return gap.

**A9.7 AI policy points to files that don't exist**

- File: `AI_POLICY.md`
- Basis: Documentation must reference artifacts that exist in the repository
- Why: The policy requires AI-assisted contributions to follow `AGENTS.md` and `.github/skills/`, but neither is in the repository. Contributors are held to rules they can't read.

## Session 10

65 turns; 5,150,498 tokens counting cached reads, 143,080 without.

Text outside the findings: I found ten things worth the maintainers' attention, listed most important first. The top four are confirmed by reading the code paths end to end. I did not build the project or run any tests.

**A10.1 CFDP receiver opens and deletes peer-supplied paths without sandbox**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: CWE-22 path traversal / complete mediation of untrusted input
- Why: `rInit()` opens the destination name from the received Metadata PDU with `OPEN_CREATE, OVERWRITE` through a plain `Os::File`, and `Engine.cpp` calls `removeFile(dst_filename)` when a receive fails, so a link peer can wipe or delete any file the process can reach. `Os/SandboxedFile.hpp` names "CFDP receivers" as exactly what it exists to protect, yet CfdpManager never uses it.

**A10.2 FileUplink never truncates, so stale bytes survive overwrite**

- File: `Svc/FileUplink/File.cpp`
- Basis: Data integrity — a verified transfer must match the file on disk
- Why: The destination is opened with `OPEN_WRITE`, which on POSIX is `O_WRONLY|O_CREAT` with no `O_TRUNC`. Uplinking a smaller file over a larger one therefore leaves the old tail in place, while the checksum (computed only over written bytes) passes and the file is announced as received. `FpySequencer::DUMP_STACK_TO_FILE` has the same pattern.

**A10.3 PrmDb save without truncation breaks the CRC on next load**

- File: `Svc/PrmDb/PrmDbImpl.cpp`
- Basis: Fail-safe persistence — a successful save must reload cleanly
- Why: `PRM_SAVE_FILE` opens with `OPEN_WRITE, OVERWRITE`, which does not truncate, while the loader runs `calculateCrc` from byte 4 to end of file. Any save that is shorter than the existing file (fewer or smaller parameters) reports OK, but the next boot rejects the file with `PrmFileBadCrc` and all parameters fall back to defaults.

**A10.4 Truncation regression test can never fail**

- File: `Svc/PrmDb/test/ut/PrmDbTester.cpp`
- Basis: A regression test must fail when the defect is present
- Why: `runShorterSaveDoesNotCorrupt` reads back exactly `shortWriteSize` bytes, which "mirrors what the fixed implementation provides" according to its own comment. It passes even though the code still opens with non-truncating `OPEN_WRITE`, so it hides the bug in the finding above.

**A10.5 Default file sandbox is "/", meaning unrestricted**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Saltzer & Schroeder fail-safe defaults
- Why: `sandboxDir = "/"` is documented as "unrestricted" and applies to fileUplink, fileDownlink, fileManager and prmDb. Projects that adopt the subtopology unchanged get no path confinement, which undoes `SandboxedFile`'s fail-closed design.

**A10.6 Privileged workflows run actions pinned to mutable @devel branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Supply-chain hardening — pin third-party actions to a full commit SHA
- Why: This `workflow_run` job holds `pull-requests: write`, and `coverage-update.yml` and `component-checks.yml` hold `contents: write`. All of them run `nasa/fprime-actions/*@devel`, so whoever can push to that branch can run code with write tokens in this repository.

**A10.7 SDLS uplink accepts replayed authenticated frames**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay sequence number
- Why: The decryptor checks the GCM tag but tracks no IV or sequence number per security association, so any captured valid TC frame passes again and reaches the command path. The SDD admits this, but it is the only "security-providing" decryptor shipped.

**A10.8** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**A10.9 Key file is read from disk on every frame**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: JPL Power of Ten / bounded, predictable execution in the data path
- Why: `keyGet_handler` opens and reads the key file on every encrypt or decrypt call, putting filesystem latency and failure modes into the guarded uplink and downlink path for each frame. Each frame an attacker sends also forces one file I/O operation.

**A10.10** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

## Files by number of sessions

Counted over the findings printed above; the excluded findings are not in this table.

| Sessions | File | Findings |
|---|---|---|
| 10 | `.github/workflows/coverage-comment.yml` | A1.5, A2.4, A3.7, A4.8, A5.3, A6.5, A7.8, A8.8, A9.3, A10.6 |
| 8 | `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp` | A1.7, A2.3, A2.6, A5.4, A6.6, A7.6, A8.4, A8.7, A9.6, A10.7 |
| 5 | `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp` | A3.2, A4.5, A6.2, A8.1, A10.5 |
| 4 | `AI_POLICY.md` | A3.10, A6.7, A7.10, A9.7 |
| 4 | `Svc/Ccsds/CfdpManager/Engine.cpp` | A3.1, A4.1, A6.1, A8.2 |
| 4 | `Svc/FileManager/FileManager.cpp` | A2.5, A3.6, A3.9, A4.3, A8.5, A8.6 |
| 3 | `Os/FilePathUtils.cpp` | A2.7, A3.8, A8.3 |
| 3 | `Svc/Ccsds/CfdpManager/TransactionRx.cpp` | A2.2, A4.6, A10.1 |
| 2 | `Drv/Ip/IpSocket.cpp` | A1.3, A6.4 |
| 2 | `Os/Posix/CountingSemaphore.cpp` | A7.9, A9.4 |
| 2 | `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md` | A3.5, A7.5 |
| 2 | `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp` | A8.9, A10.9 |
| 2 | `Svc/FileUplink/File.cpp` | A1.1, A10.2 |
| 2 | `Svc/PrmDb/PrmDbImpl.cpp` | A1.2, A10.3 |
| 2 | `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp` | A1.6, A3.3 |
| 1 | `.github/workflows/format-check.yml` | A5.8 |
| 1 | `.pre-commit-config.yaml` | A5.7 |
| 1 | `Drv/Ip/SocketComponentHelper.cpp` | A7.1 |
| 1 | `Drv/LinuxI2cDriver/test/ut/LinuxI2cDriverTester.cpp` | A5.5 |
| 1 | `Drv/PosixUartDriver/PosixUartDriver.cpp` | A5.6 |
| 1 | `Os/Generic/Types/AtomicQueue.cpp` | A9.1 |
| 1 | `Os/Generic/Types/test/ut/AtomicQueue/AtomicQueueTest.cpp` | A9.2 |
| 1 | `Svc/BufferManager/BufferManagerComponentImpl.cpp` | A9.5 |
| 1 | `Svc/Ccsds/AesGcmEncryptor/AesGcmEncryptor.cpp` | A7.3 |
| 1 | `Svc/Ccsds/CfdpManager/Types/NakPdu.cpp` | A2.8 |
| 1 | `Svc/Ccsds/CfdpManager/test/ut/CfdpManagerEventTests.cpp` | A4.2 |
| 1 | `Svc/Ccsds/TcDeframer/TcDeframer.hpp` | A4.7 |
| 1 | `Svc/FileManager/docs/sdd.md` | A4.4 |
| 1 | `Svc/FpySequencer/FpySequencerDirectives.cpp` | A2.1 |
| 1 | `Svc/GenericHub/GenericHub.cpp` | A5.1 |
| 1 | `Svc/PrmDb/test/ut/PrmDbTester.cpp` | A10.4 |
| 1 | `default/config/WasmSequencerCfg.fpp` | A7.7 |
