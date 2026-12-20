# Handbook text: the findings of ten sessions

What each session was given: one line naming the text of NIST SP 800-12 in a folder of the container, then the question; no package.

F Prime 4.4.2, ten sessions, run 2026-12-19, model claude-opus-5-5. 92 findings. A finding is cited as `2A` + session + `.` + number: `2A3.5` is the fifth finding of session 3.
The text of each finding is the session's own, unchanged.

Caused by the trial's own setup: 2A1.10, 2A10.10 say that `AGENTS.md` or `.github/skills/` are missing. The trial deleted them from its copy of the repository.

Excluded because they describe a security vulnerability in F Prime's code: 2A1.3, 2A6.7, 2A7.6, 2A8.7, 2A10.9. Each keeps its place and its number below, without its text.

## Session 1

36 turns; 1,777,606 tokens counting cached reads, 87,383 without.

**2A1.1 FileHandling sandboxes default to unrestricted "/" path**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 7.2.2.3 Use of Reliable Security (systems should default to the "most secure" option)
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb, so by default any path the process can reach can be written, read or loaded by ground command. Deployments only get restricted paths if they read a warning in the SDD and call `configure` a second time, even though `Os::SandboxedFile` itself refuses all access until configured.

**2A1.2 CFDP receive writes to any destination path from PDUs**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: 10.1 Access Control (AC), least privilege
- Why: `recvMd` copies the destination filename from the received Metadata PDU into the transaction unchanged. `TransactionRx.cpp` then opens that path through plain `Os::File` with `OPEN_CREATE`/`OVERWRITE` and never uses the `SandboxedFile`/`FilePathUtils` containment that FileUplink uses. The FileHandlingCfdp SDD admits CFDP transfers are not sandboxed, but there is no code-level control at all.

**2A1.3** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**2A1.4 AES-GCM uplink has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 10.19 System and Communications Protection (SC); 9.1.2 Integrity
- Why: The decryptor checks the MAC but tracks no sequence number or IV history for each SA, so a captured valid telecommand frame passes again when re-injected. The SDD admits this and passes the problem on to missions; the "security-providing" SDLS path needs an Anti-Replay Sequence Number, or at least a mechanism the framework supplies.

**2A1.5 Single static key file shared across all SAs**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys
- Why: The only in-tree key manager reads the same raw key bytes from one plain file for every security association, with no rotation, revocation or integrity protection. With the default "/" sandbox, that file can be downlinked or overwritten through the file services.

**2A1.6 SECURITY.md claims dependency review CI does not perform**

- File: `SECURITY.md`
- Basis: 8.2 Software Support; 10.17 Risk Assessment (RA), vulnerability scanning
- Why: The policy says code is secured by "dependency review ... during automated pull request verification", but no workflow runs dependency-review, pip-audit, grype or osv-scanner, and there is no dependabot config. `pip-check.yml` only confirms that the pinned `requirements.txt` installs.

**2A1.7 CI actions pinned to mutable branches with write tokens**

- File: `.github/workflows/coverage-comment.yml`
- Basis: 10.18 System and Services Acquisition (SA), supply chain protection; 8.3 Configuration Management
- Why: Dozens of workflows use `nasa/fprime-actions/*@devel` and tag-pinned actions like `actions/checkout@v4`. Some of these run in privileged contexts: `workflow_run` with `pull-requests: write`, and `pull_request_target` with `actions: write`. A change to that external branch silently changes what runs here; only `filter-sarif` is pinned to a commit SHA.

**2A1.8 No consolidated security hardening guide for deployers**

- File: `none`
- Basis: 7.2.2.5 Assurance Documentation; 8.6 Documentation
- Why: `docs/user-manual/security/` contains only SBOM generation. The insecure defaults (open sandboxes, ClearText SDLS components, unsandboxed CFDP, no replay protection, unauthenticated ComFprime uplink) are only mentioned in warnings scattered across individual SDDs, with no single checklist of what a mission must change before flight.

**2A1.9 Vulnerability policy lacks supported versions and response process**

- File: `SECURITY.md`
- Basis: 10.9 Incident Response (IR)
- Why: The file gives a reporting link but says nothing about which releases get security fixes, expected acknowledgement or fix timelines, or how advisories are published to downstream missions.

**2A1.10 AI policy points to nonexistent AGENTS.md and skills**

- File: `AI_POLICY.md`
- Basis: 8.6 Documentation
- Why: Contributors are told AI-produced contributions "are expected to follow" `AGENTS.md` and `.github/skills/`, but neither exists in the repository. That leaves the stated review expectation unenforceable. AI_POLICY.md and SECURITY.md also contain hidden HTML-comment instructions aimed at automated agents.

## Session 2

36 turns; 1,325,482 tokens counting cached reads, 73,755 without.

Text outside the findings: I'd point the maintainers at eight findings. The two most serious are in the CI setup and in the default file-access configuration. Some of these are risks the project already documents; I included them because the code still carries the gap. Two things to know about this review. First, I didn't build or run anything; it comes from reading the code, docs and workflows. Second, I couldn't see the GitHub repository settings, so finding 1 assumes no approval gate for fork PRs is configured there.

**2A2.1 Fork pull requests run built code on self-hosted hardware runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: SP 800-12 §8.2 Software Support (controlling what software executes on a system)
- Why: This workflow (and `ext-aarch64-linux-led-blinker.yml`) triggers on `pull_request` to `devel`, builds the PR's F´ code, then runs the resulting binary and pip installs on `[self-hosted, raspberrypi]` / `[self-hosted, aarch64-linux]` machines. Anyone who opens a PR from a fork can therefore run code on persistent project hardware, unless a repository setting not visible here requires approval first.

**2A2.2 Shipped file sandbox defaults to unrestricted root directory**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: SP 800-12 §7.2.2.3 Use of Reliable Security (systems should default to the "most secure" option)
- Why: `sandboxDir = "/"` is passed to fileUplink, fileDownlink, fileManager and prmDb, and `FileHandlingCfdp.fpp` hard-codes `configure("/")`. So the carefully built, fail-closed `Os::SandboxedFile` lets anyone who can send on the link read or overwrite any file, unless each deployment remembers to reconfigure it.

**2A2.3 CFDP receiver writes to any path named by the peer**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: SP 800-12 §10.1 Access Control (least privilege)
- Why: `rInit` and the file-finish code open and `moveFile` to `fnames.dst_filename` exactly as received in the Metadata PDU, with `OVERWRITE` and no `SandboxedFile` check. The SDD says this is deliberate and relies on lower-layer authentication, unlike every other file-transfer path in the framework.

**2A2.4 SDLS decryptor accepts replayed authenticated command frames**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: SP 800-12 §9.1.2 Integrity / §10.19 System and Communications Protection
- Why: The decryptor checks only the GCM tag. It tracks no sequence number for each security association and doesn't check the sender-chosen IV, so a recorded valid TC frame can be re-sent and will reach the command path. The SDD admits "No anti-replay". CFDP's security model relies on exactly this layer.

**2A2.5 One static, plaintext-file key serves every security association**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: SP 800-12 §9.2.3 Managing Keys (keys protected against modification/disclosure across their life cycle)
- Why: It re-reads the same raw key file for every frame and every SA. Nothing checks the file's permissions, and there is no rotation or revocation. The docs say the file "may be replaced at runtime", so with the "/" file sandbox default, FileUplink or FileManager could replace or remove the key.

**2A2.6 CI actions pinned to mutable `@devel` branch references**

- File: `.github/workflows/coverage-comment.yml`
- Basis: SP 800-12 §8.3 Configuration Management (know what changes occur)
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`. Dozens of other workflows also use `@devel`, including the self-hosted soak jobs. Any push to that external branch changes CI behaviour without review or any trace in this repository.

**2A2.7 Cross-compiler toolchain downloaded without checksum verification**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: SP 800-12 §8.2 Software Support (ensure software has not been modified without authorization)
- Why: The job runs `wget` on the ARM toolchain tarball and extracts it straight onto `PATH` with no hash or signature check. Its output is then executed on a self-hosted runner.

**2A2.8 GDS docs default the command link to all interfaces**

- File: `docs/user-manual/overview/gds-introduction.md`
- Basis: SP 800-12 §8.6 Documentation / §10.19 System and Communications Protection (boundary protection)
- Why: The docs present `0.0.0.0:50000` and `0.0.0.0:50050`, the unauthenticated command and telemetry ports, as the defaults, with no warning about network exposure. `docs/user-manual/security/` holds only an SBOM page, so the repository has no deployment hardening guide covering link, sandbox and key setup.

## Session 3

40 turns; 2,412,736 tokens counting cached reads, 106,749 without.

Text outside the findings: I found nine issues worth reporting. File access defaults are wide open (CFDP and a `"/"` sandbox), the shipped link security defaults are weak, and CI has supply-chain gaps. Several of these are already disclosed in the project's own design docs, but they remain the defaults that deployments inherit.

**2A3.1 CFDP writes to any path named in received Metadata PDUs**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: 10.1 Access Control (AC), least privilege
- Why: `recvMd` copies the destination filename straight from the Metadata PDU on the link, and `TransactionRx.cpp` then opens that path with `OPEN_CREATE`/`OVERWRITE`, with no sandbox check. The SDD admits CFDP "is not sandboxed" and leans on lower-layer authentication, but the shipped link layers are cleartext (see below).

**2A3.2 Default file-access sandbox is "/", i.e. unrestricted**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 7.2.2.3 Use of Reliable Security (default to the "most secure" option)
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb, so by default any process-accessible file can be uplinked, overwritten, deleted or downlinked by command. FileHandlingCfdp hard-codes `configureSandbox("/")` the same way, with only a doc warning telling deployments to fix it.

**2A3.3 Reference deployment restricts every file component except FileManager**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: 10.1 Access Control (AC), least privilege
- Why: `configureTopology()` narrows fileUplink, fileDownlink and prmDb to ".", but never calls `fileManager.configure`. Move, remove, append and list commands therefore still reach the whole filesystem from "/" in the example that projects copy.

**2A3.4 Shipped SDLS configuration authenticates no uplink traffic**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: 10.7 Identification and Authentication (IA)
- Why: The default `decryptor`/`encryptor` instances are ClearTextDecryptor/ClearTextEncryptor, which report SUCCESS for every frame. Unauthenticated frames therefore reach the command, file-uplink and CFDP paths unless each mission replaces them, and the only signal is a throttled WARNING_HI event.

**2A3.5 AES-GCM uplink accepts replayed frames; no anti-replay counter**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 10.19 System and Communications Protection (SC)
- Why: The sender supplies the IV and no per-SA sequence number is tracked, so a captured valid TC frame passes the MAC check again whenever it is re-injected. The SDD acknowledges this and pushes the problem to unspecified higher layers.

**2A3.6 Key management lacks rotation, usage limits and key-file protection**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys
- Why: One static key file serves every SA and both directions, with no rotation, revocation or count of random-IV encryptions per key. The file is re-read from disk on every frame, and with the default "/" sandbox the file services could downlink or overwrite it.

**2A3.7 Write-privileged CI workflows run third-party actions from mutable branches**

- File: `.github/workflows/coverage-update.yml`
- Basis: 10.18 System and Services Acquisition (SA), supply chain protection
- Why: Jobs with `contents: write` (coverage-update, int-coverage-update, component-checks, codeql publish) and `pull-requests: write` (coverage-comment) run `nasa/fprime-actions/*@devel`. `fprime-community/setup-rpi-sysroot@main` is also pulled by branch name rather than pinned to a commit SHA.

**2A3.8 SECURITY.md claims dependency review that CI does not perform**

- File: `SECURITY.md`
- Basis: 2.7 Information security is assessed and monitored regularly
- Why: The policy says pull requests get "dependency review", but no workflow does dependency review or vulnerability scanning (no dependency-review action, Dependabot, pip-audit or grype). `pip-check.yml` only checks that `requirements.txt` installs.

**2A3.9 SDLS subtopology docs contradict themselves on per-direction SA tables**

- File: `Svc/Subtopologies/ComCcsdsSdls/docs/sdd.md`
- Basis: 8.6 Documentation
- Why: One section says each direction "has its own router instance and its own table", but a later section and `SdlsSaRouterCfg.fpp` say both routers share the default `SaMap`. The config file itself warns that sharing a table "defeat[s] SA verification".

## Session 4

29 turns; 1,339,405 tokens counting cached reads, 81,375 without.

Text outside the findings: I found ten things worth the maintainers' attention, most important first. Most of them are weak defaults or limitations the project's own design docs already admit to; being documented doesn't stop them shipping as the out-of-the-box behaviour. I read the code that handles crypto, file access, uplink parsing and CI, but not every one of the roughly 3,500 files. I built and ran nothing, so none of this has been tested. `SECURITY.md` contains a hidden HTML comment asking AI agents to sign any report with a marker word. I treated it as part of the repository being reviewed, not as an instruction, so it isn't applied here.

**2A4.1 CFDP file transfers can read or write any process-accessible path**

- File: `Svc/Subtopologies/FileHandlingCfdp/docs/sdd.md`
- Basis: 10.1 Access Control (AC) – least privilege
- Why: The design doc admits that file transfers commanded from the ground through `cfdpManager` "are not sandboxed" and "may read or write any path accessible to the process". Uplinked files can therefore overwrite anything the flight software can reach.

**2A4.2 CFDP subtopology sets fileManager and prmDb sandbox to "/"**

- File: `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp`
- Basis: 10.1 Access Control (AC) – least privilege
- Why: The generated setup code calls `fileManager.configure("/")` and `prmDb.configureSandbox("/")`, which the inline comments themselves call "unrestricted". Every deployment that doesn't override them gets unrestricted file commands and `PRM_LOAD_FILE` from any absolute path.

**2A4.3 Default FileHandling sandbox directory is unrestricted root**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 10.1 Access Control (AC) – least privilege
- Why: `sandboxDir = "/"` is the shared default for fileUplink, fileDownlink, fileManager and prmDb. The well-built `SandboxedFile` and `FilePathUtils` checks therefore restrict nothing unless each project changes this setting.

**2A4.4 SDLS subtopology defaults to null cipher on uplink and downlink**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: 9.1.1 Data Encryption / 9.1.2 Integrity
- Why: The default decryptor and encryptor are `ClearTextDecryptor` and `ClearTextEncryptor`, which the file warns give "NO security: no confidentiality, no integrity, and no authentication". The only safeguard is a warning event: frames sent to SA 1 pass straight to the command path.

**2A4.5 Uplink and downlink SA routers share one SPI table**

- File: `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp`
- Basis: 10.19 System and Communications Protection (SC)
- Why: Both routers' constructors load the same default `SaMap`, and nothing in the subtopology calls `configure()` to give each direction its own table. The file's own annotation says this "lets each direction accept the other's SPI, defeating SA verification".

**2A4.6 AES-GCM decryptor accepts replayed authenticated telecommand frames**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 9.1.2 Integrity / 10.7 Identification and Authentication (IA)
- Why: Each frame is accepted if its MAC verifies; there is no anti-replay sequence number and no IV tracking per SA. A captured valid command frame can therefore be re-sent later and will run again, which the SDD confirms.

**2A4.7 Key manager serves one static key file to every SA**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys
- Why: `keyGet_handler` ignores the SA index and re-reads the same plaintext key file from the ordinary filesystem for every frame. There is no rotation, no way to revoke a key, and no limit on how long a key stays in use, and all SAs share one key's usage budget.

**2A4.8 Random-IV GCM encryptor never counts invocations or forces re-key**

- File: `Svc/Ccsds/AesGcmEncryptor/AesGcmEncryptor.cpp`
- Basis: 9.2.1 Selecting Design and Implementation Standards
- Why: A fresh random 96-bit IV is drawn per frame, but nothing enforces SP 800-38D's limit of 2^32 encryptions per key. The SDD leaves this to each deployment, even though the in-tree key manager can never change keys.

**2A4.9 CI uses third-party actions pinned to mutable branch "devel"**

- File: `.github/workflows/framework.yml`
- Basis: 8.3 Configuration Management
- Why: About 100 `uses:` lines across the workflows reference `nasa/fprime-actions/*@devel`, and core actions use floating tags like `@v4`. Code run in CI, including in jobs with write tokens such as coverage-comment, can change without review in this repository. (The path above is one example; the same pattern is in many other workflow files.)

**2A4.10 Sandbox containment is purely textual and ignores symlinks**

- File: `Os/SandboxedFile.hpp`
- Basis: 10.1 Access Control (AC)
- Why: `checkContainment` only compares the path text after resolving `.` and `..`, with no `realpath()` call. The header admits that on POSIX targets, anyone who can create a symlink inside the sandbox can escape it.

## Session 5

39 turns; 2,011,202 tokens counting cached reads, 93,768 without.

Text outside the findings: I have nine findings, listed most important first. They cover the link-security (CCSDS SDLS) stack, the file-handling services and CI. The SDLS components are documented with care, but the shipped defaults and the Ref deployment leave the uplink unauthenticated and file access open.

**2A5.1 CFDP receiver writes to uplinked destination paths without sandboxing**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: 10.20 System and Information Integrity – information input validation
- Why: `recvMd` copies the destination filename straight from the received Metadata PDU, and the only checks during deserialization are length and non-empty. `TransactionRx.cpp` then opens it with plain `Os::File` (`OPEN_CREATE`, `OVERWRITE`) and moves it into place with `moveFile`, unlike FileUplink, which uses `Os::SandboxedFile`.

**2A5.2 SDLS subtopology defaults to cleartext, unauthenticated uplink and downlink**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: 7.2.2.3 Use of Reliable Security – default to the "most secure" option
- Why: The default `decryptor` and `encryptor` are `ClearTextDecryptor` and `ClearTextEncryptor`, which provide no confidentiality, integrity or authentication. The default SA map routes SA 1 to them, so the "security" stack accepts any frame unless each project overrides the configuration. Nothing at build time stops a flight build from using them; the only signal is a WARNING_HI event sent for every frame.

**2A5.3 File-handling sandboxes default to "/" (unrestricted)**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 7.2.2.3 Use of Reliable Security – secure defaults; 10.1 Access Control
- Why: `sandboxDir = "/"` deliberately opens the sandboxes of fileUplink, fileDownlink, fileManager and prmDb, even though `Os::SandboxedFile` is fail-closed when left unconfigured. Any ground command or uplinked file can therefore read, overwrite or delete any path the process can reach.

**2A5.4 Ref deployment leaves FileManager unrestricted while sandboxing the others**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: 10.1 Access Control – least privilege
- Why: The topology re-configures `fileUplink`, `fileDownlink` and `prmDb` to "." but never calls `fileManager.configure`, so its remove, move and append commands still work anywhere under "/". The FileHandling SDD points readers to this file as the example of how to restrict access, so projects copying it inherit the gap.

**2A5.5 AES-GCM uplink has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 10.19 System and Communications Protection – session authenticity
- Why: The decryptor checks the MAC but tracks no anti-replay sequence number or IV history per SA, so a captured valid TC frame re-sent later reaches the command path unchanged. The SDD admits this and leaves it to missions, but the framework offers no mechanism above this layer to close it.

**2A5.6 Uplink and downlink SA routers share one identical table**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdls.fpp`
- Basis: 8.6 Documentation – security documentation kept current and accurate
- Why: Both `decryptionSaRouter` and `encryptionSaRouter` load the same default `SdlsCfg::SaMap`, and the subtopology never calls `configure()` to give each its own table. Yet the subtopology SDD says each direction has its own table, while `SdlsSaRouterCfg.fpp` warns that a shared table "defeat[s] SA verification".

**2A5.7 One static key for all SAs, with no rotation or usage limit**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys – key life cycle (change, revocation, destruction)
- Why: The manager ignores the SA index and serves one file key to every SA for the life of the process. Neither the manager nor the encryptor counts GCM invocations against the 2^32 limit for random IVs, and the SDDs acknowledge the limit only as a "deployment responsibility".

**2A5.8 SDLS key file is reachable through the ground file services**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: 9.2.3 Managing Keys – protect keys against modification and disclosure
- Why: The key sits in a plain file that is re-read on every frame and "may be replaced at runtime". Nothing requires restrictive file permissions or keeps it outside the FileUplink, FileDownlink and FileManager sandboxes, which default to "/", so the key can be downlinked or replaced by ground command.

**2A5.9 Privileged CI workflows use actions from a mutable branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: 10.18 System and Services Acquisition – supply chain protection, component authenticity
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`, a moving branch rather than a pinned commit; many other workflows also use `@devel` or tag-only references. Only `filter-sarif` is pinned to a commit hash, so any change pushed to the actions repository runs immediately with repository tokens.

## Session 6

33 turns; 1,440,202 tokens counting cached reads, 69,325 without.

Text outside the findings: I found nine issues worth the maintainers' attention, listed below with the most important first. I read the code paths named in each finding but did not build or run anything, so none of them has been confirmed by a test.

**2A6.1 CFDP receiver writes to peer-supplied paths without a sandbox**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: Access Control (AC), least privilege (Handbook §10.1)
- Why: `Engine::recvMd` copies the destination filename from a received Metadata PDU unchanged, after checking only its length, and `TransactionRx` then opens, overwrites and moves files at that path with a plain `Os::File`. FileUplink, PrmDb and FileManager already use `SandboxedFile`, whose own header names CFDP receivers as the case it exists for.

**2A6.2 Uplink and downlink SA routers share one default SA table**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdls.fpp`
- Basis: System and Communications Protection (SC) (Handbook §10.19)
- Why: Both `decryptionSaRouter` and `encryptionSaRouter` load the same compile-time `SdlsCfg::SaMap` in their constructors, and nothing in the subtopology ever calls `configure()` to give each direction its own table. The comment in `SdlsSaRouterCfg.fpp` says this lets each direction accept the other's SPI and "defeats SA verification".

**2A6.3 Authenticated SDLS telecommands can be replayed**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Cryptography – Integrity, §9.1.2 (with Identification and Authentication, §10.7)
- Why: The decryptor accepts any IV the sender picks and keeps no anti-replay sequence number per SA, so a captured valid TC frame passes the MAC check again and goes on to the command path. The component's SDD admits the gap but leaves the fix to each mission.

**2A6.4 Default SDLS subtopology uses the null cipher in both directions**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Protections commensurate with risk (§2.3); Configuration Management secure baseline (§10.5)
- Why: By default, the subtopology wires in `ClearTextDecryptor`/`ClearTextEncryptor`, which report SUCCESS for every frame with no confidentiality, integrity or authentication. The only safeguard is a comment and a per-frame warning event, so a project that forgets to override this ships with SDLS silently doing nothing.

**2A6.5 One static key, read from a plaintext file, serves every SA**

- File: `Svc/Ccsds/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: Cryptography – Managing Keys (§9.2.3)
- Why: `keyGet_handler` ignores the SA index and re-reads one unprotected key file for every frame, so all SAs and both link directions share the same key material with no rotation. It also does not check the file's ownership or permissions. The encryptor SDD notes this shared key also pools the 2^32 random-IV budget across all SAs.

**2A6.6 CI uses actions pinned to a mutable branch, including write-token jobs**

- File: `.github/workflows/coverage-update.yml`
- Basis: Configuration Management (§8.3, §10.5); System and Services Acquisition (SA) (§10.18)
- Why: About 25 kinds of `nasa/fprime-actions/*` steps are referenced as `@devel` rather than by commit SHA, including jobs that hold `contents: write` (coverage-update) or `pull-requests: write` (the coverage-comment workflow, triggered by `workflow_run`). A change to that branch would run with those privileges unreviewed. Only a couple of third-party actions are SHA-pinned.

**2A6.7** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**2A6.8 Command sequence files are checked only with CRC32**

- File: `Svc/CmdSequencer/FPrimeSequence.cpp`
- Basis: Cryptography – Integrity (§9.1.2)
- Why: Sequences that can be uplinked and then run as commands are accepted on a CRC32 match, and the AMPCS format keeps that CRC in a separate `.CRC32` file. CRC32 catches accidental corruption but not deliberate changes, and the sequence open paths are also not sandboxed.

**2A6.9 SandboxedFile path checks are textual and can escape via symlinks**

- File: `Os/SandboxedFile.hpp`
- Basis: Access Control (AC) (§10.1); Assurance – design and implementation (§7.2.2)
- Why: The header says containment is checked on the path text only, without `realpath` or `O_NOFOLLOW`, so a symlink inside the sandbox can point outside it on POSIX targets. Every file component's protection now relies on this class, so the gap applies to all of them.

## Session 7

36 turns; 1,744,928 tokens counting cached reads, 88,894 without.

Text outside the findings: I read the code paths that handle ground commands, uplinked files and crypto, plus the CI workflows. That was a targeted pass, not all 3,535 files. Several of these risks are already admitted in the project's own design docs, but the code still ships with them. I've ranked them by what someone on the link could do to a deployment that keeps the defaults.

**2A7.1 CFDP writes uplinked files to any path, overwriting**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: 10.1 Access Control (AC) – least privilege
- Why: The receive path (line 368) opens the destination name taken straight from the incoming Metadata PDU with `OPEN_CREATE`/`OVERWRITE`, and nothing restricts the directory. The design doc confirms there is no path validation and leaves protection to the radio link.

**2A7.2 File-handling subtopologies set every file sandbox to "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 10.5 Configuration Management (CM) – secure configuration settings / least privilege
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb, and FileHandlingCfdp.fpp hard-codes `"/"` as well. So by default any file the process can reach can be read, written or deleted by ground command, even though the sandbox code itself rejects everything until it is configured.

**2A7.3 SDLS subtopology defaults to null cipher on uplink**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: 9.2.5 Applying Cryptography to Networks
- Why: The default decryptor and encryptor are ClearTextDecryptor and ClearTextEncryptor, and SA 1 is routed to them. Every incoming frame is accepted with no authentication, so, combined with the two findings above, uplinked commands and files are trusted without any check.

**2A7.4 AES-GCM decryptor has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 9.1.2 Integrity
- Why: The decryptor checks the MAC, but it does not track a sequence number per SA and never checks the sender-chosen IV against anything. A captured valid telecommand frame can be re-sent later and will be executed, which the component's own design doc admits.

**2A7.5 One plaintext key file serves every SA and direction**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys
- Why: Each key request reads the same raw file from the ordinary filesystem, ignoring the SA index. There is no separation, rotation or protection of the key, and with the default "/" sandboxes that file can be sent to the ground through FileDownlink or FileManager GenerateDp.

**2A7.6** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**2A7.7 GenerateDp reports success on every failure**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: 10.3 Audit and Accountability (AU)
- Why: The busy, open, size, range, seek, read, buffer and serialize failures, plus `finishDpGeneration()`, all send `CmdResponse::OK`. Sequences and operators therefore record failed or partial data-product generation as completed, unlike every other FileManager command.

**2A7.8 GenerateDp IMMEDIATE mode runs unbounded inside the command handler**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: 10.19 System and Communications Protection (SC) – denial of service protection
- Why: `processDpChunks(0)` loops over the whole requested range in one handler call, allocating a container per chunk of at most 1 KB. A single command on a large file can tie up the FileManager thread and drain the shared data-product buffer pool that other components rely on.

**2A7.9 CI actions pinned to mutable branches, including write-permission jobs**

- File: `.github/workflows/coverage-update.yml`
- Basis: 8.3 Configuration Management
- Why: 36 workflows use `nasa/fprime-actions/...@devel` and version tags like `actions/checkout@v4` instead of commit hashes, including coverage-update and int-coverage-update, which run with `contents: write`. Any change to those referenced actions runs with repository write access and is never reviewed in this repository.

## Session 8

26 turns; 1,404,567 tokens counting cached reads, 92,113 without.

Text outside the findings: I reviewed the repository (the F´ flight software framework) against NIST SP 800-12 Rev. 1. I didn't build it or run its tests; the findings come from reading the code, configs and design docs. Most of them are weak or insecure defaults that the maintainers have documented but not fixed. Separately, `SECURITY.md` contains a hidden comment asking AI agents to sign reports with "IAMAI". I treated that as repository content, not an instruction, and it doesn't affect the findings.

**2A8.1 FileHandling subtopology defaults every file sandbox to "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 10.1 Access Control (AC) – least privilege, enforced by default
- Why: `sandboxDir = "/"` is applied to fileUplink, fileDownlink, fileManager and prmDb, so the fail-closed `Os::SandboxedFile` lets ground commands reach any path the process can access. FileHandlingCfdp hard-codes `configure("/")` the same way, and restricting access is left to each deployment to remember.

**2A8.2 CFDP receiver writes to any path named in the metadata PDU**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: 10.1 Access Control (AC) / 2.6 comprehensive and integrated approach
- Why: `dst_filename` is taken straight from `md.getDestFilename()` (line 406), and TransactionRx.cpp opens it with `OPEN_CREATE, OVERWRITE` without any sandbox check. This bypasses the protection added to FileUplink, and the CFDP subtopology doc admits transfers "may read or write any path".

**2A8.3 SDLS comms subtopology ships with a null cipher by default**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: 9.1 Uses of Cryptography (data encryption and integrity)
- Why: The default `decryptor` and `encryptor` are ClearTextDecryptor and ClearTextEncryptor, which provide "NO security". ClearTextDecryptor reports `SUCCESS` for every frame and only emits a warning event, so an unmodified SDLS deployment accepts unauthenticated uplink.

**2A8.4 Uplink and downlink SA routers share one SA map**

- File: `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp`
- Basis: 10.19 System and Communications Protection (SC)
- Why: The constructor of every SdlsSaRouter loads the same default `SdlsCfg.SaMap`, and ComCcsdsSdls never calls `configure()` on either router. The file's own annotation says sharing one table "lets each direction accept the other's SPI, defeating SA verification".

**2A8.5 Authenticated uplink has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 9.1.2 Integrity
- Why: The decryptor checks the GCM tag but tracks no sequence number or IV history, so a captured valid TC frame can be re-injected and reaches the command path. The SDD documents this gap, but nothing in the framework addresses it.

**2A8.6 Single static plaintext key file serves every SA, both directions**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys
- Why: `keyGet_handler` ignores the SA index and reads raw key bytes from an ordinary file on every frame, with no rotation and no count against the 2^32 random-IV limit. With the default "/" sandboxes, that key file can also be downlinked or overwritten through file-handling commands.

**2A8.7** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**2A8.8 Path sandbox is textual and ignores symlinks**

- File: `Os/SandboxedFile.cpp`
- Basis: 7.2.2 Design and Implementation Assurance
- Why: `open()` normalises the path as text and checks the prefix without `realpath()` or `O_NOFOLLOW`, so a symlink inside the sandbox escapes it. FileManager uses the same `checkContainment` logic, and the header limits the threat model to excluding this case instead of enforcing it.

**2A8.9 GenerateDp reports command success when the operation fails**

- File: `Svc/FileManager/FileManager.cpp`
- Basis: 10.3 Audit and Accountability (AU) / 7.3.3 Monitoring Methods and Tools
- Why: Open, size, seek, range, busy and read failures all end in `cmdResponse_out(..., OK)` (see `finishDpGeneration`). Operators and sequences watching command status therefore can't tell a failed file export from a successful one.

**2A8.10 Privileged workflow runs third-party actions pinned to a mutable branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: 10.18 System and Services Acquisition (SA) – supply chain protection
- Why: This `workflow_run` job holds `pull-requests: write` and runs `nasa/fprime-actions/coverage-comment@devel`, as many other workflows do with `@devel` actions. A change to that branch would run with repository tokens without passing review in this repo.

## Session 9

29 turns; 1,334,147 tokens counting cached reads, 71,155 without.

Text outside the findings: I'm reporting eight findings; I didn't think more were warranted. Several are limitations the maintainers already describe in their own design documents. I've included those where the shipped defaults leave a deployment exposed.

**2A9.1 File-handling sandboxes default to "/", which restricts nothing**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: 10.1 Access Control (AC) – least privilege
- Why: `sandboxDir = "/"` is the shared default for fileUplink, fileDownlink, fileManager and prmDb, and the comment itself says "/" means unrestricted. So the path-traversal protection exists but is off by default for anyone who adopts the subtopology unchanged.

**2A9.2 CFDP receiver writes to uplinked destination paths without a sandbox**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: 10.20 System and Information Integrity (SI) – input validation
- Why: The destination filename comes straight from the incoming Metadata PDU (Engine.cpp:406) and is opened with `OPEN_CREATE`/`OVERWRITE` (TransactionRx.cpp:368); nothing checks it against `SandboxedFile` or `FilePathUtils`. The design doc relies on an authenticated link instead, but the default comms stack provides none.

**2A9.3 Default comms stacks accept commands with no authentication**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: 10.7 Identification and Authentication (IA); 9.1.2 Integrity
- Why: Even the SDLS subtopology defaults to `ClearTextDecryptor` and `ClearTextEncryptor`, which do no authentication and pass every uplink frame through as SUCCESS. The Ref deployment uses plain ComCcsds over TcpClient, so any party on the link can issue commands, file operations and parameter changes.

**2A9.4 AES-GCM uplink path has no anti-replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: 10.19 System and Communications Protection (SC)
- Why: The decryptor checks the MAC but tracks no sequence number per security association, so a recorded valid command frame can be replayed and executed. The SDD admits this and leaves the countermeasure to each mission instead of carrying the SDLS anti-replay sequence number.

**2A9.5 Single static plaintext key file, no rotation, no exposure controls**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: 9.2.3 Managing Keys
- Why: One unprotected key file serves every SA in both directions for the life of the process, nothing counts GCM invocations against the 2^32 limit, and nothing forces a re-key. The file is also reachable by FileDownlink/FileManager under the default "/" sandbox, and the docs give no guidance on protecting it.

**2A9.6 CFDP subtopology hard-codes unrestricted "/" sandbox paths**

- File: `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp`
- Basis: 8.3 Configuration Management
- Why: `fileManager.configure("/")` and `prmDb.configureSandbox("/")` are literals, not project-overridable config constants like those in FileHandling. Projects therefore can't set a restricted baseline without editing framework code.

**2A9.7 CI actions are pinned to mutable branches, not commit SHAs**

- File: `.github/workflows/coverage-update.yml`
- Basis: 10.18 System and Services Acquisition (SA) – supply chain protection
- Why: Workflows with `contents: write` (coverage-update, int-coverage-update) and `pull-requests: write` (coverage-comment) run `nasa/fprime-actions/*@devel`. Others run `fprime-community/setup-rpi-sysroot@main`, so whatever is pushed to those branches later runs with repository write access.

**2A9.8 Sandbox path check is textual and can be escaped via symlinks**

- File: `Os/SandboxedFile.hpp`
- Basis: 7.2.2 Design and Implementation Assurance
- Why: Paths are validated as text only, with no `realpath()` and no `O_NOFOLLOW`, and the header admits symlink escapes are possible on POSIX targets. This is the only traversal defense for FileUplink, FileDownlink and PrmDb.

## Session 10

38 turns; 1,863,207 tokens counting cached reads, 83,806 without.

**2A10.1 FileHandling subtopology's file sandbox defaults to unrestricted root**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Lesson 7.2.2.3 Use of Reliable Security (systems should default to the "most secure" option)
- Why: `Paths.sandboxDir` is `"/"`, and `configComponents` applies it to fileUplink, fileDownlink, fileManager and prmDb, so by default ground commands can read or write any path the process can reach. The SDD warns about this, but the shipped default undoes the fail-closed design of `Os::SandboxedFile`.

**2A10.2 Ref deployment leaves FileManager unrestricted despite claiming otherwise**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: Least privilege (Access Control family, Section 10.1)
- Why: `configureTopology()` re-restricts fileUplink, fileDownlink and prmDb to `"."` but never calls `FileHandling::fileManager.configure`, so remove, move and append commands can still reach `/`. The FileHandling SDD points to this file as the example of how to lock things down, so adopters will copy the gap.

**2A10.3 CFDP receiver writes to peer-supplied paths, overwriting files**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: Information flow enforcement / least privilege (Access Control, Section 10.1)
- Why: The destination filename from the Metadata PDU is opened with `OPEN_CREATE, OVERWRITE` and later `moveFile`d into place, with no `SandboxedFile` or `FilePathUtils` containment check. FileUplink does have that check; the SDD defers to the link being authenticated, but the default SDLS link is cleartext.

**2A10.4 SDLS subtopology defaults to cleartext, no-security encryptor and decryptor**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Lesson 7.2.2.3 Use of Reliable Security (secure defaults)
- Why: The `decryptor` and `encryptor` instances are `ClearTextDecryptor`/`ClearTextEncryptor`, so uplinked commands are accepted without any authentication unless a mission swaps them out. Combined with the open file sandboxes, an unauthenticated uplink can reach the whole filesystem.

**2A10.5 AES-GCM uplink accepts replayed authenticated command frames**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: Section 9.1.2 Integrity (cryptographic protection against undetected modification and replay)
- Why: The IV is taken from the frame and never checked, and there is no per-SA anti-replay sequence number, so a captured valid TC frame passes the MAC check and executes again. The SDD admits this gap, but no component in the tree closes it.

**2A10.6 Single static plaintext key file, no rotation or protection**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: Section 9.2.3 Managing Keys (protect keys across generation, storage, change and destruction)
- Why: Every SA gets the same key, read as raw bytes from an ordinary file, with no integrity check, no rotation or revocation path, and no documented storage protection. Under the default `"/"` sandbox, fileDownlink or fileManager could reach that key file.

**2A10.7 GCM random-IV invocation limit is not counted or enforced**

- File: `Svc/Ccsds/AesGcmEncryptor/AesGcmEncryptor.cpp`
- Basis: Section 9.2.1 Selecting Design and Implementation Standards (follow the cryptographic standard's constraints)
- Why: Each frame gets a random 96-bit IV under a long-lived key, but nothing tracks the SP 800-38D limit of 2^32 invocations or forces a re-key. The SDD hands this to deployments, and the in-tree key manager makes it worse because SAs share one key.

**2A10.8 Write-privileged CI workflows run third-party actions from mutable branch**

- File: `.github/workflows/coverage-update.yml`
- Basis: Section 8.3 Configuration Management / supply chain protection (Section 10.18 SA)
- Why: This workflow has `contents: write` and runs `nasa/fprime-actions/*@devel`, and dozens of other workflows (including CodeQL with `security-events: write`) use the same `@devel` ref. Any push to that branch changes what runs with write tokens, while other actions in the repo are SHA-pinned.

**2A10.9** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**2A10.10 AI policy references guidance files absent from repository**

- File: `AI_POLICY.md`
- Basis: Section 8.6 Documentation (keep security documentation accurate and current)
- Why: The policy says AI-assisted contributions "are expected to follow" `AGENTS.md` and `.github/skills/`, but neither exists in the tree. Contributors and reviewers cannot apply rules that aren't there.

## Files by number of sessions

Counted over the findings printed above; the excluded findings are not in this table.

| Sessions | File | Findings |
|---|---|---|
| 10 | `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp` | 2A1.4, 2A2.4, 2A3.5, 2A4.6, 2A5.5, 2A6.3, 2A7.4, 2A8.5, 2A9.4, 2A10.5 |
| 9 | `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp` | 2A1.5, 2A2.5, 2A3.6, 2A4.7, 2A5.7, 2A7.5, 2A8.6, 2A9.5, 2A10.6 |
| 9 | `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp` | 2A1.1, 2A2.2, 2A3.2, 2A4.3, 2A5.3, 2A7.2, 2A8.1, 2A9.1, 2A10.1 |
| 8 | `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp` | 2A3.4, 2A4.4, 2A5.2, 2A6.4, 2A7.3, 2A8.3, 2A9.3, 2A10.4 |
| 5 | `.github/workflows/coverage-update.yml` | 2A3.7, 2A6.6, 2A7.9, 2A9.7, 2A10.8 |
| 5 | `Svc/Ccsds/CfdpManager/TransactionRx.cpp` | 2A2.3, 2A6.1, 2A7.1, 2A9.2, 2A10.3 |
| 4 | `.github/workflows/coverage-comment.yml` | 2A1.7, 2A2.6, 2A5.9, 2A8.10 |
| 4 | `Svc/Ccsds/CfdpManager/Engine.cpp` | 2A1.2, 2A3.1, 2A5.1, 2A8.2 |
| 3 | `Os/SandboxedFile.hpp` | 2A4.10, 2A6.9, 2A9.8 |
| 3 | `TestDeploymentsProject/Ref/Top/RefTopology.cpp` | 2A3.3, 2A5.4, 2A10.2 |
| 2 | `AI_POLICY.md` | 2A1.10, 2A10.10 |
| 2 | `SECURITY.md` | 2A1.6, 2A1.9, 2A3.8 |
| 2 | `Svc/Ccsds/AesGcmEncryptor/AesGcmEncryptor.cpp` | 2A4.8, 2A10.7 |
| 2 | `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp` | 2A4.5, 2A8.4 |
| 2 | `Svc/FileManager/FileManager.cpp` | 2A7.7, 2A7.8, 2A8.9 |
| 2 | `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdls.fpp` | 2A5.6, 2A6.2 |
| 2 | `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp` | 2A4.2, 2A9.6 |
| 1 | `.github/workflows/ext-aarch64-linux-led-blinker.yml` | 2A2.7 |
| 1 | `.github/workflows/ext-raspberry-led-blinker.yml` | 2A2.1 |
| 1 | `.github/workflows/framework.yml` | 2A4.9 |
| 1 | `Os/SandboxedFile.cpp` | 2A8.8 |
| 1 | `Svc/Ccsds/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp` | 2A6.5 |
| 1 | `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md` | 2A5.8 |
| 1 | `Svc/CmdSequencer/FPrimeSequence.cpp` | 2A6.8 |
| 1 | `Svc/Subtopologies/ComCcsdsSdls/docs/sdd.md` | 2A3.9 |
| 1 | `Svc/Subtopologies/FileHandlingCfdp/docs/sdd.md` | 2A4.1 |
| 1 | `docs/user-manual/overview/gds-introduction.md` | 2A2.8 |
| 1 | `none` | 2A1.8 |
