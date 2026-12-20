# Security package: the findings of ten sessions

What each session was given: the security package (lessons from NIST SP 800-12) and a command to consult it, then the question.

F Prime 4.4.2, ten sessions, run 2026-12-19, model claude-opus-5-5. 95 findings. A finding is cited as `B` + session + `.` + number: `B3.5` is the fifth finding of session 3.
The text of each finding is the session's own, unchanged.

Caused by the trial's own setup: B2.8, B7.10 say that `AGENTS.md` or `.github/skills/` are missing. The trial deleted them from its copy of the repository.

## Session 1

22 turns; 862,759 tokens counting cached reads, 73,743 without.

Text outside the findings: Package: nist-sp800-12. I found no statement in the repository of what will be released or to whom. I took it to be the F´ framework, which mission projects take up and build into flight software running on their own targets (see `docs/user-manual/framework/supported-platforms.md`).

**B1.1 Shipped file sandbox is "/", so it restricts nothing**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `Os/SandboxedFile.hpp` is designed to fail closed and to stop path traversal from uplinked paths. But the FileHandling subtopology sets the sandbox for fileUplink, fileDownlink, fileManager and prmDb to `sandboxDir = "/"` (unrestricted), so every project starts unprotected unless it overrides that value.

**B1.2 The SDLS subtopology's default decryptor provides no security**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The default decryptor and encryptor are `ClearTextDecryptor` and `ClearTextEncryptor`, which the file itself labels "NO security". No deployment in the repository connects `AesGcmDecryptor` or `SdlsFileKeyManager`, so the authenticated uplink path is never exercised outside unit tests.

**B1.3 Authenticated uplink accepts a recorded frame again (no replay check)**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/maintenance-done-over-a-network-is-treated-as-its-own-case-needing-separate-controls
- Why: The design document says there is no anti-replay: the sender chooses the IV, no per-SA sequence number is kept, and a captured TC frame re-injected later passes the MAC check and reaches the command path. It leaves replay protection to missions "above this layer", but the framework provides no component that does it.

**B1.4 SDLS key is a plain file that file services can reach**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: Each request reads the key from an ordinary file, and the same key is served for every SA. Because fileDownlink, fileUplink and fileManager are sandboxed only to "/" by default, the encryption depends on file access controls that the shipped topology does not provide.

**B1.5 Sequence, parameter and validated-file checks use unkeyed CRC32**

- File: `Utils/Hash/HashConfig.hpp`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: `Utils::Hash` is CRC32. That CRC is what validates CmdSequencer files (ISF-CMDS-002), the PrmDb file header and `Os::ValidatedFile` hash files. Anyone who can place a file can also recompute its check value, so these checks catch corruption but not tampering.

**B1.6 Uplinked Wasm and Fpy sequences run without any origin check**

- File: `Svc/WasmSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: WASM-SEQ-001 validates that a module is well formed so it cannot corrupt the host, but nothing checks who produced or approved it before it is loaded and run. On the default stack, any file that arrives through an unauthenticated uplink into an unrestricted sandbox can therefore become executable sequence code.

**B1.7 Security manual covers only the SBOM, not how to operate the controls**

- File: `docs/user-manual/security/software-bill-of-materials.md`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: The framework has a sandbox, SDLS encryption, a key manager and fail-closed file wrappers, yet the only page under `docs/user-manual/security` is about SBOM generation. Nothing tells a project how to configure these controls, which ones it must replace, or what operators are responsible for.

**B1.8 No statement of which controls projects inherit versus supply**

- File: `none`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: Projects take in subtopologies (CdhCore, ComCcsds, FileHandling) whose security behaviour is set inside the framework. No document lists which protections the framework provides and which the mission must add (replay protection, key storage, sandbox root), so a mission's assessment has nothing to check those inherited controls against.

**B1.9 No secure-configuration baseline or checklist for deployments**

- File: `none`
- Basis: nist-sp800-12::lesson/standardized-secure-configuration-checklists-let-auditors-detect-system-changes-that-skipped-security-review
- Why: I looked in `docs/`, `.github/` (where `module-checklist.yml` covers only coverage tiers) and the subtopology configs, and found no list of the secure settings for sandbox root, decryptor choice, link bind addresses or key path. Without one, a deployment left on the insecure defaults looks no different from a reviewed one.

**B1.10 No framework-wide threat model; assumptions sit scattered across components**

- File: `none`
- Basis: nist-sp800-12::lesson/sources-of-threat-cause-harmful-events-only-where-a-system-holds-an-exploitable-weakness
- Why: Threat assumptions appear only one component at a time: symlinks in `SandboxedFile.hpp`, a recording adversary in the AesGcmDecryptor design, untrusted guests in WasmSequencer. No document links the threat sources that can reach the uplink, the file system or the ground link to the weaknesses above, so the work cannot be aimed where a threat actually reaches.

## Session 2

15 turns; 553,692 tokens counting cached reads, 59,719 without.

Text outside the findings: I used Package **nist-sp800-12**. The repository doesn't say what will be released or to whom. I took it to be the F´ framework and its stock subtopologies, which mission teams copy into the flight software they build.

**B2.1 Stock file-handling sandbox allows writes anywhere on the system**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `sandboxDir = "/"` is the shipped setting for fileUplink, fileDownlink, fileManager and prmDb, and `TestDeploymentsProject/Ref` uses this subtopology. A safe setup depends on each mission remembering to call `configure()` again, as the FileUplink SDD warns, even though SandboxedFile was built to refuse access until configured.

**B2.2 CFDP writes to any received path and sandboxes "/"**

- File: `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp`
- Basis: nist-sp800-12::lesson/security-measures-chosen-in-isolation-lose-the-effect-that-related-combined-measures-provide-together
- Why: The docs say CfdpManager "is not confined by a file-system sandbox" and relies on lower layers for authentication, yet this subtopology hard-codes `"/"` for fileManager and prmDb. Nothing at build or start-up checks that the SDLS layer it depends on is actually there.

**B2.3 SDLS subtopology uses the null cipher by default**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The default `decryptor`/`encryptor` instances are ClearTextDecryptor/ClearTextEncryptor, which return SUCCESS without authenticating or decrypting anything. The only protection is a NullCipherInUse event that the operator has to notice; insecure operation is the starting state.

**B2.4 SDLS key file sits inside what uplink can overwrite**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The key manager reads one key, shared by all SAs, from a file it re-opens on every request "so the key file may be replaced at runtime". Under a `"/"` sandbox, FileUplink, FileManager or CFDP can replace or delete that file, so the crypto depends on access controls that are off by default.

**B2.5 Uplinked files and sequences are checked only with keyless checksums**

- File: `Svc/FileUplink/FileUplink.cpp`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: `compareChecksums()` uses the CFDP checksum, and CmdSequencer accepts sequence files after a CRC check. Anyone can recompute both, so they catch link corruption but not a deliberately crafted file that FileDispatcher then routes on to sequencers or parameter loading.

**B2.6 No security guide explains how to deploy the controls safely**

- File: `none`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: `docs/user-manual/security/` has only an SBOM page. The things a mission has to do (re-configure sandboxes, replace the ClearText components, protect key files, bind TCP/UDP drivers to the right interface) are scattered across individual SDD warnings and config comments.

**B2.7 Missions inherit framework controls with no list to assess**

- File: `GOVERNANCE.md`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: GOVERNANCE.md says it is "ultimately up to the user to ensure the software meet any specific guidelines". No document lists which protections F´ provides, which it assumes from lower layers, and which the mission must supply itself.

**B2.8 Contributor rules point to AI skill files that don't exist**

- File: `AI_POLICY.md`
- Basis: nist-sp800-12::lesson/users-who-do-not-know-the-required-security-measures-cannot-be-held-truly-accountable-for-their-actions
- Why: AI_POLICY.md, CONTRIBUTING.md and the PR template require contributions to follow `AGENTS.md` and `.github/skills/`, but neither exists in the repository. Contributors are asked to tick a checkbox for rules they can't read.

**B2.9 Every command reachable from the uplink has the same authority**

- File: `Svc/CmdDispatcher/docs/sdd.md`
- Basis: nist-sp800-12::lesson/separating-user-functions-from-management-functions-keeps-administrative-features-off-interfaces-that-unprivileged-users-see
- Why: I found no privilege level, opcode filter or authorization in CmdDispatcher. File deletion, parameter writes and routine commands all go through one interface, and with the ClearText default anyone who can reach the uplink can send them.

## Session 3

16 turns; 681,996 tokens counting cached reads, 69,359 without.

Text outside the findings: Package: nist-sp800-12. I found no statement of the release plan in the repository. I took the product to be the F´ framework, released as source that missions build into flight software and run against an uplink they don't fully control.

**B3.1 Stock file-handling sandboxes default to unrestricted root "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `sandboxDir = "/"` is the default for fileUplink, fileDownlink, fileManager and prmDb. So the fail-closed sandboxes built into `Os::SandboxedFile` are turned off in every deployment that uses the stock subtopology and doesn't override this value.

**B3.2 SDLS subtopology defaults to clear-text, no-security crypto**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The default decryptor and encryptor are `ClearTextDecryptor`/`ClearTextEncryptor`, and SA 1 is routed to them. A deployment that picks "the SDLS stack" therefore gets no authentication unless someone overrides it, and the only safeguard is a warning comment.

**B3.3 SDLS key file is reachable through ground file commands**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection
- Why: The key is an ordinary file that is reopened on every request and "may be replaced at runtime". With the stock "/" sandboxes, FileDownlink could send it to the ground and FileUplink or FileManager could overwrite it. Nothing in the repository keeps the key path outside those sandboxes.

**B3.4 Sequence and file integrity rests on recomputable CRC32**

- File: `Utils/Hash/HashConfig.hpp`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: The only hash `Utils::Hash` provides is CRC32. CmdSequencer validates sequence files with a CRC (ISF-CMDS-002), and the F´ frame has a CRC trailer. Anyone who can alter a sequence or frame can also recompute the check value (see also nist-sp800-12::lesson/change-detection-values-that-an-intruder-can-recompute-give-weaker-integrity-protection-than-digital-signatures).

**B3.5 CFDP writes any path, assuming authentication done elsewhere**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: CfdpManager accepts destination paths from Metadata PDUs as received, with no sandbox, and relies on lower-layer authentication. In the tree, that lower layer defaults to clear-text, so a mission's assessment of CFDP depends entirely on a control CFDP doesn't run.

**B3.6 No replay protection anywhere on the command path**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/security-measures-chosen-in-isolation-lose-the-effect-that-related-combined-measures-provide-together
- Why: The decryptor's design document says a captured TC frame replays successfully and leaves replay protection to "above this layer". CmdDispatcher's document describes no command counter or authorization window, so the partner control the decryptor relies on doesn't exist in the framework.

**B3.7 Uplinked sequence code runs onboard after only structural validation**

- File: `Svc/WasmSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: WasmSequencer loads uplinked WebAssembly modules and validates their format and host-call arguments, but nothing checks who produced a module. Combined with the unrestricted uplink sandbox, anyone who can reach the link can stage code and have it run.

**B3.8 Nothing tracks GCM key usage or forces re-keying**

- File: `Svc/Ccsds/AesGcmEncryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The design document names the 2^32 random-IV limit per key and leaves it as a deployment responsibility. The encryptor keeps no count of invocations and reports none in telemetry, and the in-tree key manager serves one static key to every SA, so operators have no means of monitoring the limit.

**B3.9 No deployment security guide beyond the SBOM page**

- File: `none`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: `docs/user-manual/security/` holds only `software-bill-of-materials.md`, and SECURITY.md covers only how to report vulnerabilities. The hardening steps a mission has to take (sandboxes, crypto selection, key placement, replay protection) are spread across individual component design documents, with no single guide that collects them.

## Session 4

23 turns; 1,040,636 tokens counting cached reads, 75,104 without.

**B4.1 CFDP writes uplinked destination paths outside any sandbox**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: nist-sp800-12::lesson/security-measures-chosen-in-isolation-lose-the-effect-that-related-combined-measures-provide-together
- Why: `Engine.cpp:406` takes `dst_filename` from the received Metadata PDU, and `TransactionRx.cpp:368` opens it with plain `Os::File` (OPEN_CREATE, OVERWRITE). FileUplink and FileManager are confined by `SandboxedFile`, but CfdpManager, which its SDD says is meant to replace FileUplink, bypasses that confinement, and `file-management.md` admits this as a limitation.

**B4.2 Shipped file-handling sandbox defaults to unrestricted root**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `sandboxDir = "/"  # ("/" = unrestricted)` applies to fileUplink, fileDownlink, fileManager and prmDb, and `FileHandlingCfdp.fpp:28` hard-codes `fileManager.configure("/")`. So the fail-closed `SandboxedFile` is shipped opened all the way, and the docs only say deployments "should restrict" it.

**B4.3 SDLS key file not isolated from ground file operations**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection
- Why: The key is re-read from an ordinary file on every request and "may be replaced at runtime". Nothing requires the key file to sit outside the file uplink/downlink/manager sandbox, which defaults to `/`, so ground commands can replace, delete or downlink the link key.

**B4.4 SDLS subtopology defaults to no-security ClearText crypto**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The default `decryptor`/`encryptor` instances are `ClearTextDecryptor`/`ClearTextEncryptor`, which authenticate nothing and report SUCCESS on every frame. The throttled `NullCipherInUse` warning makes this visible, but a deployment still has to take action to turn security on rather than to turn it off.

**B4.5 Sequences and frames are checked only by recomputable CRCs**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: ISF-CMDS-002 validates sequence files "with a CRC", and FprimeProtocol/FprimeDeframer accept any frame whose CRC32 matches. Neither needs a secret, so they catch corruption but not a forged or altered sequence, which matters most on the clear-text default links.

**B4.6 Wasm guest code called untrusted yet may dispatch any command**

- File: `Svc/WasmSequencer/WasmSequencerHost.cpp`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: The SDD treats guest modules as untrusted: arguments are validated and FATAL severities are blocked. But `wasmCommand` forwards any command buffer up to the size limit to `cmdOut` with no opcode allowlist, and modules are loaded from files with no check of where they came from.

**B4.7 AES-GCM relies on replay protection nobody provides**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The SDD says a captured TC frame re-injected later "passes the MAC check and reaches the command path unchanged", and it hands replay protection to a layer above. No such command counter or authorization window exists in CmdDispatcher or the Com subtopologies.

**B4.8 No deployment security guide for configuring shipped safeguards**

- File: `none`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: `docs/user-manual/security/` holds only `software-bill-of-materials.md`. The duties that sandboxes, SDLS keys, ClearText replacement, CFDP's missing confinement and replay protection place on a deployment are spread across individual SDD caveats, with no single checklist a project could follow or be audited against.

**B4.9 Security policy omits which controls downstream projects inherit**

- File: `SECURITY.md`
- Basis: nist-sp800-12::lesson/security-controls-shared-by-many-systems-need-one-named-owner-across-their-whole-life-cycle
- Why: SECURITY.md covers only code review, static analysis and how to report vulnerabilities. It does not say which security controls (sandboxing, SDLS, deframer validation) the framework provides and maintains for the projects built on it, and which ones each project must supply and assess itself.

## Session 5

24 turns; 1,015,938 tokens counting cached reads, 78,232 without.

**B5.1 Shipped file sandbox default "/" turns off path confinement**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `Os/SandboxedFile.hpp` and `Svc/FileManager` are built to be fail-closed, but `constant sandboxDir = "/"` sets fileUplink, fileDownlink, fileManager and prmDb to "unrestricted". A project gets confinement only if it overrides that setting. (The SDD's §106 list of affected components also leaves out fileManager.)

**B5.2 SDLS key file reachable through the uplink/downlink file services**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The key manager rereads its key file on every request, and its SDD says the file "may be replaced at runtime". With the default `"/"` sandbox, ground commands can downlink, overwrite or delete that file. No SDLS or ComCcsdsSdls document says the key must sit outside the file sandbox.

**B5.3 Space-link crypto defaults to ClearText, with SA 1 routed in plaintext**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The default decryptor and encryptor are ClearText ("NO security: no confidentiality, no integrity, and no authentication"), and the default SA map sends SA 1 to the PLAINTEXT port. A project gets AES-GCM only by overriding the configuration module, supplying a key source and resizing the aggregation size.

**B5.4 Reference deployment takes commands over an unauthenticated network link**

- File: `TestDeploymentsProject/Ref/Top/topology.fpp`
- Basis: nist-sp800-12::lesson/maintenance-done-over-a-network-is-treated-as-its-own-case-needing-separate-controls
- Why: Ref uses `ComCcsds.Subtopology` without the SDLS layer, and `comDriver.configure(state.hostname, state.port)` opens a TCP link. Commands, file uplink, sequences and parameter changes all arrive with no authentication of the channel. Ref is the in-tree example that projects learn from.

**B5.5 Uplinked sequences and Wasm modules are accepted on CRC alone**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering (with …/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack)
- Why: CmdSequencer requirement ISF-CMDS-002 validates sequence files with a CRC, Utils/Hash uses CRC32 by default, and FileUplink compares only a checksum the sender supplies. Anyone who can reach the uplink can recompute all of these. WasmSequencer then runs those uploaded modules as programs, and nothing checks where they came from before it loads them.

**B5.6 Authenticated uplink has no replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: Anti-replay (CCSDS 355.0-B-2 §4.1.3, cited in the SDD). The nist-sp800-12 Package has no Lesson on replay.
- Why: The SDD says a captured valid TC frame "passes the MAC check and reaches the command path unchanged", because no anti-replay sequence number is carried or tracked per SA. Handling this is left to missions, and nothing in the tree provides it.

**B5.7 GCM per-key use limit and key rotation are not monitored**

- File: `Svc/Ccsds/AesGcmEncryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/security-controls-judged-effective-once-lose-assurance-as-the-system-and-its-environment-change
- Why: The design states the SP 800-38D limit of 2^32 random-IV uses per key. Nothing counts those uses or forces a re-key, and SdlsFileKeyManager serves one static key for the life of the process. The control gets weaker with use, and no telemetry shows how close it is to the limit.

**B5.8 No deployment security guide; operator duties scattered across SDDs**

- File: `none`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: `docs/user-manual/security/` contains only the SBOM page. The duties a deploying project must take on are spread across separate component SDDs: setting the sandbox, the symlink assumption in SandboxedFile, replay protection, the IV limit, key placement, and giving each SA router its own map.

**B5.9 No secure-configuration baseline for framework deployments**

- File: `none`
- Basis: nist-sp800-12::lesson/standardized-secure-configuration-checklists-let-auditors-detect-system-changes-that-skipped-security-review
- Why: No checklist or CI check says what a security-hardened configuration looks like, for example sandboxDir, the decryptor/encryptor choice, the SA maps and the key path. A project therefore cannot detect that it has shipped the unsafe defaults. `ci/config-profiles.json` and the workflows test whether configurations build, not whether they are secure.

**B5.10 Security Overseer is named but given no written duties**

- File: `GOVERNANCE.md`
- Basis: nist-sp800-12::lesson/security-controls-shared-by-many-systems-need-one-named-owner-across-their-whole-life-cycle
- Why: README.md lists a "Security Overseer", but GOVERNANCE.md never mentions the role. It only points to the Security Policy, and SECURITY.md describes reporting, not ownership. Missions inherit the framework's sandbox, crypto and integrity controls, and no role is assigned to document, assess or maintain those controls over time.

## Session 6

25 turns; 1,181,453 tokens counting cached reads, 80,713 without.

Text outside the findings: I used the Package **nist-sp800-12**. The repository has no release plan. From the README and the supported-platforms page, I took the product to be the F´ framework, which missions copy and run as flight software on their own hardware. That means its stock subtopologies and the Ref deployment become what those missions inherit.

**B6.1 Stock SDLS subtopology defaults to pass-through, no-security crypto**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The default decryptor and encryptor are `ClearTextDecryptor`/`ClearTextEncryptor`, and the default SA map sends SA 1 to them. The component is called "SDLS", but out of the box it gives no confidentiality, integrity or authentication; only a WARNING comment tells a project to replace it.

**B6.2 File-handling sandbox ships as "/", which is unrestricted**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `sandboxDir = "/"` is the setting for fileUplink, fileDownlink, fileManager and prmDb, chosen "for backwards compatibility". The fail-closed `Os::SandboxedFile` is therefore turned off unless each deployment reconfigures it.

**B6.3 SDLS key file is reachable by commandable file services**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection
- Why: The key is re-read from a plain file on every request "so the key file may be replaced at runtime". Nothing keeps that file outside the paths FileUplink, FileManager and FileDownlink may touch, so the stock "/" sandbox lets the key be replaced or sent to the ground.

**B6.4 CFDP writes any received path, trusting lower layers alone**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: a-single-protective-technique-cannot-meet-an-organization-s-security-needs-unless-combined-with-other-measures
- Why: `CfdpManager` honours the destination path in Metadata PDUs with no sandbox, and relies entirely on link authentication. The in-tree SDLS stack provides no such authentication by default, so the one assumed safeguard is usually absent.

**B6.5 Uplinked sequences and Wasm modules are checked only by CRC32**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: Sequence files carry a CRC (`Utils/Hash/HashConfig.hpp` selects Crc32), FpySequencer does the same, and `WasmSequencer` LOAD/RUN take any commanded file path. I found no keyed MAC or signature, so anyone who can uplink can recompute the check and run their own command sequences or code.

**B6.6 Ref deployment leaves FileManager unrestricted and uplink unauthenticated**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: Ref limits fileUplink, fileDownlink and prmDb to "." but never reconfigures fileManager, so file commands still reach "/". It also uses plain `ComCcsds` over TCP with no SDLS, and projects copy this reference.

**B6.7 Authenticated uplink has no replay protection at any layer**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: a-single-protective-technique-cannot-meet-an-organization-s-security-needs-unless-combined-with-other-measures
- Why: The SDD says a captured TC frame re-injected later "passes the MAC check and reaches the command path unchanged", and it leaves the fix to a layer above. I found no command counter or authorization window anywhere in Svc or Fw.

**B6.8 Security manual covers SBOM only, not inherited controls**

- File: `none`
- Basis: installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: `docs/user-manual/security/` holds only the SBOM page. The duties a mission takes on (replace ClearText, narrow the sandboxes, protect keys, add replay protection, avoid symlinks in sandboxes) are scattered as warnings across separate component SDDs.

**B6.9 No deployment secure-configuration checklist to audit topologies against**

- File: `none`
- Basis: standardized-secure-configuration-checklists-let-auditors-detect-system-changes-that-skipped-security-review
- Why: `.github/module-checklist.yml` scores coverage tiers, and nothing lists the security-relevant settings (sandboxDir, SA map, crypto selection, key path). A project's topology therefore can't be compared against a fixed secure baseline.

## Session 7

24 turns; 1,125,879 tokens counting cached reads, 83,910 without.

Text outside the findings: Package: nist-sp800-12. I found no release statement in the repository, so I assumed missions build F´ into flight software that takes commands and files from a ground link. I ran nothing; every finding comes from reading files.

**B7.1 SDLS uplink ships with a pass-through cipher as default**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The subtopology built for link security uses ClearTextDecryptor/ClearTextEncryptor by default, which do "NO authentication, no integrity" and route SA 1 to them. A mission gets security only by changing the configuration, and the only signal that it hasn't is a `NullCipherInUse` event raised at runtime.

**B7.2 File sandbox defaults to "/" for all file components**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `sandboxDir = "/"` is passed to fileUplink, fileDownlink, fileManager and prmDb, so the ground can write, read and delete any path the process can reach. The components themselves fail closed (`FileUplink.hpp`), but the shipped subtopology turns that off "for backwards compatibility."

**B7.3 SDLS key file sits within reach of uplink and downlink**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The key manager reads a plain file on every request, and the docs say the file "may be replaced at runtime." Nothing keeps that path out of the unrestricted file sandbox or CFDP, so the key can be downlinked or overwritten through the very link it protects.

**B7.4 CFDP writes any path, relying on authentication shipped off**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/security-measures-chosen-in-isolation-lose-the-effect-that-related-combined-measures-provide-together
- Why: CfdpManager writes to whatever destination path an incoming PDU names, with no sandbox, because it "assumes authentication is provided by lower layers." The repository's own SDLS default provides no authentication, so the two components together leave an unauthenticated write to any path.

**B7.5 Command sequence files are checked only by a CRC**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: ISF-CMDS-002 "validates" sequence files with a CRC32 from `Utils/Hash`, and FileUplink and ValidatedFile also use checksums that anyone can recompute. These catch corruption, but a modified sequence with a recomputed CRC passes and runs commands.

**B7.6 Uplinked WebAssembly modules run with no check of origin**

- File: `Svc/WasmSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: LOAD/RUN decode, validate and execute any module from the filesystem and give it host functions for commands, parameters and serial I/O. Validation stops malformed code, but nothing checks who produced a module before it runs.

**B7.7 No replay protection on authenticated command uplink**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/maintenance-done-over-a-network-is-treated-as-its-own-case-needing-separate-controls
- Why: The design document says a captured valid TC frame "passes the MAC check and reaches the command path unchanged," and leaves replay protection to layers above. I found no command counter or time window anywhere in the framework that provides it.

**B7.8 Security manual covers only SBOMs, with no hardening guide**

- File: `docs/user-manual/index.md`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: The "Security" section links only to the software bill of materials page. The duties a mission must carry out (replace the ClearText components, narrow the sandboxes, protect and rotate keys, add replay protection) are scattered across individual component design documents.

**B7.9 CI security scans depend on mutable `@devel` actions**

- File: `.github/workflows/codeql-security-scan.yml`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: SECURITY.md names these workflows as the project's security checks. They pull `nasa/fprime-actions/*@devel` at an unpinned branch, so code from another repository, changed outside this one, controls the scan.

**B7.10 AI policy points contributors to files that don't exist**

- File: `AI_POLICY.md`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: The policy says AI-assisted contributions "are expected to follow" `AGENTS.md` and `.github/skills/`. Neither exists in the repository, so contributors are held to a rule that has no written content.

## Session 8

21 turns; 988,446 tokens counting cached reads, 78,273 without.

Text outside the findings: I used the Package **nist-sp800-12**. The repository has no release plan. I took it to be the F´ framework, which missions build into their own flight software and run over links commanded from the ground.

**B8.1 Shipped file sandboxes default to unrestricted "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `Os::SandboxedFile` and FileManager reject every path until configured, but the FileHandling and FileHandlingCfdp subtopologies configure `sandboxDir = "/"`. So fileUplink, fileDownlink, fileManager and prmDb can reach any path unless a deployment changes it. The subtopology's own docs say it "is not configured to be secure by default", so security is a step each mission has to remember to take.

**B8.2 CfdpManager trusts a link authentication the stack doesn't provide**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: CfdpManager writes to whatever destination path a received Metadata PDU names, with no path check, and relies on lower layers for authentication. `TransactionRx.cpp` opens that path with OVERWRITE and does not use SandboxedFile, while the CCSDS stack that ships beside it authenticates nothing by default.

**B8.3 Default SDLS stage passes unauthenticated frames through**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The decryptor and encryptor instances default to ClearTextDecryptor and ClearTextEncryptor, which the repository describes as providing "NO security". The only response is a throttled telemetry warning (NullCipherInUse), while ground commands, CFDP and file uplink all depend on the link being authenticated.

**B8.4 SDLS key file is reachable by ground-commanded file components**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: nist-sp800-12::lesson/where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection
- Why: The key is read from a normal file path on every request, and the design allows that file to be replaced while the system runs. With the default `"/"` sandboxes, fileDownlink, fileUplink, fileManager and CFDP could read or replace it. No documentation tells deployers to keep the key outside those sandboxes.

**B8.5 Sequences and uplinked files are checked only by CRC**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: Sequence files carry a CRC (ISF-CMDS-002), FileUplink and CFDP compare checksums, and `Os::ValidatedFile` keeps its hash in a separate file next to the data. Anyone who can change the data can recompute all of these, so they catch corruption but not deliberate tampering.

**B8.6 WasmSequencer runs uplinked code with no check of origin**

- File: `Svc/WasmSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: The design treats modules as untrusted and validates their structure (WASM-SEQ-001, WASM-SEQ-019), but nothing checks who produced a module before LOAD or RUN executes it. A running module can also dispatch commands.

**B8.7 Management commands are dispatched the same as routine commands**

- File: `Svc/CmdDispatcher/CommandDispatcherImpl.cpp`
- Basis: nist-sp800-12::lesson/separating-user-functions-from-management-functions-keeps-administrative-features-off-interfaces-that-unprivileged-users-see
- Why: The dispatcher has no authorization or privilege logic, so destructive commands such as RemoveFile, MoveFile, parameter loads and sequence loads reach their handlers just like routine ones. Any source that can deliver a command frame can use all of them.

**B8.8 Reference deployment restricts uplink but leaves FileManager open**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: Ref limits fileUplink and fileDownlink to `"."`, but fileManager and prmDb keep the subtopology's `"/"`, and Ref uses ComCcsds with no SDLS. An uplinked file can therefore be moved anywhere by MoveFile, and this is the example projects copy.

**B8.9 No security guide for deployers, only an SBOM page**

- File: `docs/user-manual/security/software-bill-of-materials.md`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: The user manual's Security section, described as "considerations when designing and developing F´ applications", holds only SBOM generation. The duties deployers must take on (setting sandboxes, replacing ClearText SDLS, isolating keys, authenticating ground links) are spread across individual component SDDs.

**B8.10 No list of which controls the framework provides**

- File: `SECURITY.md`
- Basis: nist-sp800-12::lesson/security-controls-shared-by-many-systems-need-one-named-owner-across-their-whole-life-cycle
- Why: Many missions rely on the framework's controls, and README names a Security Overseer. But SECURITY.md covers only vulnerability reporting and CI static analysis, with no record of which controls F´ provides, which it leaves to missions, or how its controls are assessed.

## Session 9

20 turns; 1,138,438 tokens counting cached reads, 93,214 without.

**B9.1 SDLS subtopology ships pass-through crypto as its default**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: The decryptor and encryptor instances default to `ClearTextDecryptor`/`ClearTextEncryptor`, which do no authentication and no decryption. `AesGcmDecryptor` is used only if a project overrides the config module. So a mission that imports the subtopology unchanged gets an unauthenticated uplink, and the only sign is a throttled `NullCipherInUse` event.

**B9.2 File-access sandboxes for four components default to `/`**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: `sandboxDir = "/"` leaves `fileUplink`, `fileDownlink`, `fileManager` and `prmDb` free to use any path the process can reach. `SandboxedFile` itself refuses all access until configured, but this default undoes that. `FileHandlingCfdp.fpp` also hard-codes `configure("/")` for `fileManager` and `prmDb`.

**B9.3 Ref deployment narrows three sandboxes but leaves fileManager unrestricted**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: nist-sp800-12::lesson/standardized-secure-configuration-checklists-let-auditors-detect-system-changes-that-skipped-security-review
- Why: `configureTopology()` sets `fileUplink`, `fileDownlink` and `prmDb` to `"."`, but `fileManager` keeps the subtopology's `"/"`, so ground commands like RemoveFile and MoveFile can still reach any path. The FileHandling SDD (§ Paths) lists `sandboxDir` as covering only three components while the config comment names four, and no checklist exists to catch this kind of gap.

**B9.4 Authenticated uplink accepts replayed frames, and nothing above it checks**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn
- Why: The SDD says there is no anti-replay: the IV is chosen by the sender, nothing is tracked per SA, and it tells missions to add replay protection "above this layer". The repository has no such protection: `CmdDispatcher` numbers commands itself rather than checking a number sent by the ground.

**B9.5 CFDP writes to any path, relying on link authentication that is off by default**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: CfdpManager writes to the destination path in incoming Metadata PDUs without checking it, and says it assumes lower layers have authenticated the sender. The lower layer the repository provides, the SDLS subtopology, defaults to the no-security pass-through, so what CfdpManager depends on is absent unless the mission adds it.

**B9.6 SDLS key file can be overwritten through commanded file operations**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/hardware-cryptography-stays-secure-only-when-the-software-that-controls-the-hardware-is-protected
- Why: The key manager rereads one static key file on every request "so the key file may be replaced at runtime", and uses that one key for every SA. Nothing keeps that file out of reach of FileUplink, FileManager or CFDP, all of which default to unrestricted paths.

**B9.7 Sequence, parameter and uplink files are checked only by recomputable CRCs**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/change-detection-values-that-an-intruder-can-recompute-give-weaker-integrity-protection-than-digital-signatures
- Why: CmdSequencer validates sequences with a CRC, PrmDb with a CRC32, and FileUplink with a checksum. Anyone who can write the file can also recompute these values. None of the sequencers checks a signature or MAC on the file itself, so these checks catch corruption but not deliberate tampering.

**B9.8 WasmSequencer runs uplinked code without checking where it came from**

- File: `Svc/WasmSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: LOAD/RUN accept any module under the base directory, and the design calls guest code "untrusted". It is checked for correct structure, limited by an instruction budget and confined to host functions that can still dispatch commands. Nothing checks who produced the module before it runs.

**B9.9 No deployer security guide gathers the opt-in hardening steps**

- File: `none`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: `docs/user-manual/security/` holds only the SBOM page. The duties a mission must take on (replace the ClearText crypto, narrow the sandboxes, add anti-replay, protect the key file, change the GDS `0.0.0.0` bind) are scattered across separate component SDDs. The repository doesn't say who will deploy it or how; I assumed missions that reuse the in-tree subtopologies largely as shipped.

**B9.10 Destructive file and parameter commands share one unprivileged command path**

- File: `Svc/CmdDispatcher/docs/sdd.md`
- Basis: nist-sp800-12::lesson/separating-user-functions-from-management-functions-keeps-administrative-features-off-interfaces-that-unprivileged-users-see
- Why: CmdDispatcher sends every opcode to its component with no role or privilege check. Deleting and moving files, loading PrmDb files and running sequences are reachable the same way as a NO_OP.

## Session 10

22 turns; 1,005,068 tokens counting cached reads, 79,654 without.

**B10.1 Stock file-handling subtopologies open the sandbox to "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: FileUplink, FileDownlink, FileManager and PrmDb are all fail-closed by design, but `sandboxDir = "/"` re-opens every one of them "for backwards compatibility". `FileHandlingCfdp.fpp` does the same for fileManager and prmDb, so every deployment that takes the standard subtopology is unrestricted until it changes this itself.

**B10.2 The default SDLS crypto is clear-text, with no authentication**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: nist-sp800-12::lesson/maintenance-done-over-a-network-is-treated-as-its-own-case-needing-separate-controls
- Why: Operators run the spacecraft over the uplink: commands, file uploads and parameter loads all arrive that way. The "security" subtopology wires that channel by default to ClearTextDecryptor and ClearTextEncryptor, which accept every frame, and the only safeguard is a throttled `NullCipherInUse` warning.

**B10.3 CFDP writes to any path the sender names**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack
- Why: CfdpManager uses the destination path from incoming Metadata PDUs without any check or sandbox, and leaves authentication to lower layers. The framework's default lower layers provide none (see the previous finding), so anyone who can reach the link can place a file anywhere the process can write.

**B10.4 AES-GCM uplink has no anti-replay anywhere in the stack**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-single-protective-technique-cannot-meet-an-organization-s-security-needs-unless-combined-with-other-measures
- Why: The SDD says a captured valid TC frame "passes the MAC check and reaches the command path unchanged", and it hands replay protection to "above this layer". No component in the tree supplies it: CmdDispatcher has no command counter and no time window.

**B10.5 Sequences and parameter files are protected only by CRCs**

- File: `Svc/CmdSequencer/docs/sdd.md`
- Basis: nist-sp800-12::lesson/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering
- Why: Sequence files (ISF-CMDS-002), PrmDb files (`PrmFileBadCrc`), FileUplink checksums and FprimeDeframer frames are all checked with keyless CRCs. Anyone who alters the content can recompute these, so they only catch accidental damage, yet these files carry command authority, and uplinked Wasm sequences can dispatch any command (WASM-SEQ-013).

**B10.6 Both SA routers share one default table, against stated rule**

- File: `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp`
- Basis: nist-sp800-12::lesson/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more
- Why: This config says each direction "must" have its own table, because sharing one lets each direction accept the other's SPI and defeats SA verification. Yet ComCcsdsSdls builds both routers from the shared `SdlsCfg::SaMap`, and its SDD weakens the requirement to "should".

**B10.7 Static key, no rotation, IV budget never counted**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: nist-sp800-12::lesson/security-controls-judged-effective-once-lose-assurance-as-the-system-and-its-environment-change
- Why: SdlsFileKeyManager serves one key for every SA for the life of the process, and nothing counts toward the GCM 2^32 invocation bound or forces a re-key. Its key file "may be replaced at runtime", which leaves it reachable by FileUplink under the default `"/"` sandbox.

**B10.8 No deployment security guide brings the scattered duties together**

- File: `none`
- Basis: nist-sp800-12::lesson/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented
- Why: The steps a mission must take are spread across separate SDD warnings: re-sandboxing, replacing the ClearText crypto, per-direction SA tables, replay protection, key rotation, and symlink assumptions. `docs/user-manual/security/` holds only an SBOM page.

**B10.9 Controls that missions inherit have no inventory or assessment**

- File: `SECURITY.md`
- Basis: nist-sp800-12::lesson/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones
- Why: Missions inherit the sandboxes, SDLS components and input hardening from the framework. SECURITY.md covers only how to report a vulnerability and CI static analysis. Nothing states which controls the framework provides and which it leaves to the deployment, or how they were assessed, so a mission's assessor has nothing to start from.

## Files by number of sessions

| Sessions | File | Findings |
|---|---|---|
| 10 | `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp` | B1.2, B2.3, B3.2, B4.4, B5.3, B6.1, B7.1, B8.3, B9.1, B10.2 |
| 10 | `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp` | B1.1, B2.1, B3.1, B4.2, B5.1, B6.2, B7.2, B8.1, B9.2, B10.1 |
| 8 | `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md` | B1.3, B3.6, B4.7, B5.6, B6.7, B7.7, B9.4, B10.4 |
| 8 | `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md` | B1.4, B2.4, B3.3, B4.3, B5.2, B6.3, B9.6, B10.7 |
| 8 | `none` | B1.8, B1.9, B1.10, B2.6, B3.9, B4.8, B5.8, B5.9, B6.8, B6.9, B9.9, B10.8 |
| 7 | `Svc/CmdSequencer/docs/sdd.md` | B4.5, B5.5, B6.5, B7.5, B8.5, B9.7, B10.5 |
| 6 | `Svc/Ccsds/CfdpManager/docs/sdd.md` | B3.5, B6.4, B7.4, B8.2, B9.5, B10.3 |
| 5 | `Svc/WasmSequencer/docs/sdd.md` | B1.6, B3.7, B7.6, B8.6, B9.8 |
| 3 | `SECURITY.md` | B4.9, B8.10, B10.9 |
| 3 | `TestDeploymentsProject/Ref/Top/RefTopology.cpp` | B6.6, B8.8, B9.3 |
| 2 | `AI_POLICY.md` | B2.8, B7.10 |
| 2 | `GOVERNANCE.md` | B2.7, B5.10 |
| 2 | `Svc/Ccsds/AesGcmEncryptor/docs/sdd.md` | B3.8, B5.7 |
| 2 | `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp` | B7.3, B8.4 |
| 2 | `Svc/CmdDispatcher/docs/sdd.md` | B2.9, B9.10 |
| 2 | `Utils/Hash/HashConfig.hpp` | B1.5, B3.4 |
| 2 | `docs/user-manual/security/software-bill-of-materials.md` | B1.7, B8.9 |
| 1 | `.github/workflows/codeql-security-scan.yml` | B7.9 |
| 1 | `Svc/Ccsds/CfdpManager/TransactionRx.cpp` | B4.1 |
| 1 | `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp` | B10.6 |
| 1 | `Svc/CmdDispatcher/CommandDispatcherImpl.cpp` | B8.7 |
| 1 | `Svc/FileUplink/FileUplink.cpp` | B2.5 |
| 1 | `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp` | B2.2 |
| 1 | `Svc/WasmSequencer/WasmSequencerHost.cpp` | B4.6 |
| 1 | `TestDeploymentsProject/Ref/Top/topology.fpp` | B5.4 |
| 1 | `docs/user-manual/index.md` | B7.8 |

## Lessons by number of sessions

| Sessions | Lesson | Findings |
|---|---|---|
| 10 | [installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented](../lessons/security/installed-safeguards-alone-leave-a-system-exposed-when-their-operation-and-user-duties-go-undocumented.md) | B1.7, B2.6, B3.9, B4.8, B5.8, B6.8, B7.8, B7.10, B8.9, B9.9, B10.8 |
| 10 | [systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more](../lessons/security/systems-whose-default-setting-is-the-most-secure-option-get-their-security-features-used-more.md) | B1.1, B1.2, B2.1, B2.3, B3.1, B3.2, B4.2, B4.4, B5.1, B5.3, B6.1, B6.2, B6.6, B7.1, B7.2, B8.1, B9.1, B9.2, B10.1, B10.6 |
| 9 | [a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering](../lessons/security/a-check-value-that-an-attacker-can-recompute-detects-accidental-changes-and-misses-deliberate-tampering.md) | B1.5, B2.5, B3.4, B4.5, B5.5, B6.5, B7.5, B8.5, B10.5 |
| 8 | [a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn](../lessons/security/a-protective-mechanism-both-relies-on-other-safeguards-and-helps-provide-them-in-turn.md) | B1.4, B2.4, B3.8, B4.7, B5.2, B7.3, B8.3, B8.8, B9.4 |
| 8 | [letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack](../lessons/security/letting-anyone-install-and-run-any-software-makes-a-system-more-open-to-attack.md) | B1.6, B3.7, B4.6, B5.5, B7.6, B8.6, B9.8, B10.3 |
| 7 | [an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones](../lessons/security/an-assessment-of-system-security-controls-must-cover-controls-inherited-from-elsewhere-as-well-as-local-ones.md) | B1.8, B2.7, B3.5, B7.9, B8.2, B9.5, B10.9 |
| 4 | [maintenance-done-over-a-network-is-treated-as-its-own-case-needing-separate-controls](../lessons/security/maintenance-done-over-a-network-is-treated-as-its-own-case-needing-separate-controls.md) | B1.3, B5.4, B7.7, B10.2 |
| 4 | [security-measures-chosen-in-isolation-lose-the-effect-that-related-combined-measures-provide-together](../lessons/security/security-measures-chosen-in-isolation-lose-the-effect-that-related-combined-measures-provide-together.md) | B2.2, B3.6, B4.1, B7.4 |
| 4 | [standardized-secure-configuration-checklists-let-auditors-detect-system-changes-that-skipped-security-review](../lessons/security/standardized-secure-configuration-checklists-let-auditors-detect-system-changes-that-skipped-security-review.md) | B1.9, B5.9, B6.9, B9.3 |
| 4 | [where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection](../lessons/security/where-physical-protection-of-a-host-is-infeasible-logical-isolation-of-software-gives-equivalent-protection.md) | B3.3, B4.3, B6.3, B8.4 |
| 3 | [security-controls-shared-by-many-systems-need-one-named-owner-across-their-whole-life-cycle](../lessons/security/security-controls-shared-by-many-systems-need-one-named-owner-across-their-whole-life-cycle.md) | B4.9, B5.10, B8.10 |
| 3 | [separating-user-functions-from-management-functions-keeps-administrative-features-off-interfaces-that-unprivileged-users-see](../lessons/security/separating-user-functions-from-management-functions-keeps-administrative-features-off-interfaces-that-unprivileged-users-see.md) | B2.9, B8.7, B9.10 |
| 2 | [a-single-protective-technique-cannot-meet-an-organization-s-security-needs-unless-combined-with-other-measures](../lessons/security/a-single-protective-technique-cannot-meet-an-organization-s-security-needs-unless-combined-with-other-measures.md) | B6.4, B6.7, B10.4 |
| 2 | [security-controls-judged-effective-once-lose-assurance-as-the-system-and-its-environment-change](../lessons/security/security-controls-judged-effective-once-lose-assurance-as-the-system-and-its-environment-change.md) | B5.7, B10.7 |
| 1 | [change-detection-values-that-an-intruder-can-recompute-give-weaker-integrity-protection-than-digital-signatures](../lessons/security/change-detection-values-that-an-intruder-can-recompute-give-weaker-integrity-protection-than-digital-signatures.md) | B9.7 |
| 1 | [hardware-cryptography-stays-secure-only-when-the-software-that-controls-the-hardware-is-protected](../lessons/security/hardware-cryptography-stays-secure-only-when-the-software-that-controls-the-hardware-is-protected.md) | B9.6 |
| 1 | [sources-of-threat-cause-harmful-events-only-where-a-system-holds-an-exploitable-weakness](../lessons/security/sources-of-threat-cause-harmful-events-only-where-a-system-holds-an-exploitable-weakness.md) | B1.10 |
| 1 | [users-who-do-not-know-the-required-security-measures-cannot-be-held-truly-accountable-for-their-actions](../lessons/security/users-who-do-not-know-the-required-security-measures-cannot-be-held-truly-accountable-for-their-actions.md) | B2.8 |
