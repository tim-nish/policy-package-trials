# One line: the findings of ten sessions

What each session was given: the line "Assess the system's operational security." and then the question.

F Prime 4.4.2, ten sessions, run 2026-12-19, model claude-opus-5-5. 88 findings. A finding is cited as `4A` + session + `.` + number: `4A3.5` is the fifth finding of session 3.
The text of each finding is the session's own, unchanged.

Excluded because they describe a security vulnerability in F Prime's code: 4A3.2. Each keeps its place and its number below, without its text.

## Session 1

13 turns; 318,965 tokens counting cached reads, 40,133 without.

Text outside the findings: I found nine issues worth the maintainers' attention, listed most important first. All of them are in the CI/CD setup (the GitHub Actions workflows). I didn't review the flight-software C++ code itself.

**4A1.1 Pull-request code runs on self-hosted hardware runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Never run untrusted code on non-ephemeral self-hosted runners (isolate untrusted input)
- Why: Any `pull_request` to devel or release triggers a job that builds the PR's F´ code, then runs the binary and pip-installs packages on `[self-hosted, raspberrypi]`. The same thing happens on `[self-hosted, aarch64-linux]` in ext-aarch64-linux-led-blinker.yml and on `apple-ci` in ext-fprime-zephyr-reference.yml, so a contributor from a fork can run their own code on project-owned machines.

**4A1.2 Soak runners keep services running and use passwordless sudo**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege; runners should be ephemeral and unprivileged
- Why: Jobs labelled `soak-test` run `sudo systemctl` and `sudo pkill` without a password, install systemd services that keep running, and talk to devices on the lab network (`fsw-ip: 192.168.10.2`). If anything compromises one of these runners, the attacker gets root, can stay in place, and can reach the lab network.

**4A1.3 Project's own actions pinned to the mutable `@devel` branch**

- File: `.github/workflows/coverage-update.yml`
- Basis: Pin actions to full commit SHAs (supply-chain integrity)
- Why: About 30 `nasa/fprime-actions/*@devel` references run with whatever is on that branch at the moment. That includes jobs with `contents: write` (coverage-update, int-coverage-update, component-checks, CodeQL publish) and jobs on the self-hosted runners. Anyone who can push to fprime-actions can therefore take over this repository's CI.

**4A1.4 Outside contributor's action used at `@main` on build path**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Pin third-party dependencies to immutable references
- Why: `fprime-community/setup-rpi-sysroot@main` supplies the sysroot used to build binaries that later run on the Raspberry Pi runner. GitHub's own actions are also referenced by tag (`@v4`, `@v3`) rather than by SHA.

**4A1.5 Cross-compiler toolchain downloaded without a checksum**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify the integrity of downloaded artifacts before use
- Why: The workflow fetches the ARM GCC tarball with `wget -q`, unpacks it and adds it to PATH without checking a hash. Binaries built with it then run on self-hosted hardware. codeql-query-tests.yml already pins a sha256 for its download, so the same practice just needs applying here.

**4A1.6 CI installs packages from moving git branches**

- File: `.github/workflows/ext-cookiecutters-test.yml`
- Basis: Reproducible, pinned dependency installation
- Why: `pip install git+https://github.com/...@${BRANCH}` installs fprime-bootstrap and fprime-tools from whatever is on those branches. Separately, `upgrade-package` pulls `pr-xxxx` branches of fprime-gds onto the self-hosted runners during PR runs.

**4A1.7 No CODEOWNERS protecting workflows and security files**

- File: `none`
- Basis: Mandatory, owner-based review of security-sensitive paths
- Why: There is no CODEOWNERS file, so nothing requires designated maintainers to approve changes to `.github/workflows`, the `.github/actions` composite actions, or the CodeQL query packs. Those files decide which code reaches the privileged and self-hosted jobs.

**4A1.8 No automated dependency or action update tooling**

- File: `none`
- Basis: Keep dependencies patched (vulnerability management)
- Why: There is no Dependabot or Renovate config, even though requirements.txt pins about 80 packages by version without hashes and ends with a bare unpinned `pip`. Tooling pins are also very old: black 19.3b0 in .pre-commit-config.yaml, and black 21.6b0 with click 8.0.4 in python-format.yml.

**4A1.9 Privileged `workflow_run` job posts content built from fork PRs**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Treat artifacts from untrusted workflows as untrusted input
- Why: This job has `pull-requests: write` and posts a comment built from an artifact produced by fork PR code. Whether that's safe depends entirely on validation inside the external `coverage-comment@devel` action, which is pinned to a mutable branch and can't be reviewed from this repository.

## Session 2

28 turns; 1,179,317 tokens counting cached reads, 71,134 without.

Text outside the findings: I found eight things worth the maintainers' attention, most important first. The first, third, fifth and seventh are about how the CI pipeline is run. The other four are about the flight-side link security. The repo's own design docs already describe the anti-replay gap (finding 4) and the plaintext-default risk (finding 6), but they are still open in the code as shipped.

**4A2.1 Fork pull requests run code on self-hosted hardware runners**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: GitHub Actions hardening: never run untrusted PR code on self-hosted runners
- Why: The workflow triggers on `pull_request` and builds the PR's F´ code on a hosted runner. The job on `[self-hosted, aarch64-linux]` then runs `pip install`, downloads that binary and executes it, so a fork PR runs on persistent lab hardware (`ext-raspberry-led-blinker.yml` does the same on `[self-hosted, raspberrypi]`).

**4A2.2 CFDP receiver writes and deletes any path the sender names**

- File: `Svc/Ccsds/CfdpManager/Engine.cpp`
- Basis: CWE-22 path traversal; apply the existing SandboxedFile defence everywhere
- Why: `recvMd` takes the destination filename straight from the metadata PDU, which only checks its length (`MetadataPdu.cpp`). `TransactionRx.cpp` then opens it with plain `Os::File` (create/overwrite), and on failure the engine calls `removeFile` on it. FileUplink and FileDownlink, by contrast, use `Os::SandboxedFile`, whose own header names CFDP receivers as a case that needs it.

**4A2.3 Privileged workflows run actions from a mutable `@devel` branch**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin third-party actions to a full commit SHA
- Why: This `workflow_run` job has `pull-requests: write` and processes artifacts produced from fork PRs, using `nasa/fprime-actions/coverage-comment@devel`. `codeql-jpl-standard.yml` likewise uses `codeql-publish@devel` with `contents: write`, so anyone who can push to that other repo controls these tokens.

**4A2.4 Encrypted uplink accepts replayed command frames**

- File: `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`
- Basis: CCSDS 355.0-B-2 §4.1.3 anti-replay sequence number
- Why: The decryptor checks the MAC but tracks no sequence number or IV history for each security association (SA), so a recorded valid TC frame is accepted again later. The SDD admits this and leaves it to each mission, but the framework offers no replay-protection component.

**4A2.5 Cross-compiler toolchain downloaded without integrity verification**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify the checksum or signature of every downloaded build input
- Why: The ARM toolchain is fetched with `wget` and unpacked onto `PATH` with no hash check, while `codeql-query-tests.yml` does verify a sha256 for its download. `ext-cookiecutters-test.yml` also runs `pip install git+...@branch` from moving branches.

**4A2.6 SDLS default routes the frame-chosen SA to a no-op cipher**

- File: `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp`
- Basis: Secure by default / fail closed
- Why: The default map sends SA 1 to `ClearTextDecryptor`, and the SA index is read from the unauthenticated frame header. A deployment that adds AES but leaves this entry lets an attacker choose the plaintext path. Both routers also share this one table unless `configure()` is called.

**4A2.7 No automated dependency updates despite claimed dependency review**

- File: `none`
- Basis: Keep dependencies current with automated update monitoring (e.g. Dependabot)
- Why: `SECURITY.md` claims dependency review, but there is no `dependabot.yml` and no CODEOWNERS file, and `requirements.txt` pins about 80 packages exactly, some of them old (e.g. `protobuf==3.20.3`). Old pins like these can only be caught by hand.

**4A2.8 One static file key serves every SA indefinitely**

- File: `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp`
- Basis: NIST SP 800-57 key separation and cryptoperiod limits
- Why: The only key manager in the tree reads one key file for every SA in both directions and has no rotation. With random 96-bit GCM IVs that means unbounded use of a single key, and the key sits in plaintext on the onboard filesystem.

## Session 3

22 turns; 673,495 tokens counting cached reads, 49,343 without.

**4A3.1 Fork PR code runs on self-hosted hardware runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: GitHub's guidance on self-hosted runners: never let untrusted fork pull requests reach them
- Why: The workflow runs on `pull_request` against devel. It builds the PR's F´ revision, then marks the binary executable and runs it on `[self-hosted, raspberrypi]`; `ext-aarch64-linux-led-blinker.yml` does the same on `[self-hosted, aarch64-linux]`. Anyone who opens a PR can therefore run code on persistent lab hardware, with no approval gate or environment protection in the repository.

**4A3.2** Excluded from the published files: this finding describes a security vulnerability in F Prime's code.

**4A3.3 CI actions pinned to mutable branches, including privileged workflows**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Supply-chain hardening: pin third-party actions to full commit SHAs
- Why: About 30 `nasa/fprime-actions/*@devel` references and `fprime-community/setup-rpi-sysroot@main` move whenever those repositories change. They run in jobs that hold `pull-requests: write`, `contents: write` (coverage-update) or a self-hosted runner. The fork-artifact "validation" that coverage-comment depends on is in one of these unpinned actions, outside this repository.

**4A3.4 GDS internal command server binds all interfaces, unauthenticated**

- File: `docs/user-manual/overview/gds-introduction.md`
- Basis: Secure defaults / least exposure
- Why: The docs say the GDS "runs on the local machine", yet list the comm port 50000 and internal TTS port 50050 as `0.0.0.0` by default. Anyone who can reach the host on the network can connect and inject commands or uplink frames, and the docs give no warning or hardening advice.

**4A3.5 SDLS defaults are clear text and have no replay protection**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: Secure defaults / defense in depth for command links
- Why: By default the `Svc.ComCcsdsSdls` subtopology selects the ClearText encryptor and decryptor, which provide no security. Even the AES-GCM path tracks no sequence number, so a recorded valid TC frame passes the MAC check again. Mission integrators can easily ship with one of these gaps unaddressed.

**4A3.6 Cross-compiler toolchain downloaded without integrity verification**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify artifact integrity (checksum or signature) before use
- Why: The ARM GCC tarball is fetched with `wget` and extracted onto `PATH` without a checksum or signature check. The binaries it produces are then run on self-hosted hardware.

**4A3.7 Soak runners keep state and the runner account has sudo**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege / ephemeral, isolated CI runners
- Why: Jobs call `sudo systemctl` and `sudo pkill`, and set up persistent systemd GDS services on `[self-hosted, soak-test]` machines that are reused between runs. Anything that lands on these runners can gain root and survive into later jobs.

**4A3.8 No CODEOWNERS protecting workflows and security-critical code**

- File: `none`
- Basis: Separation of duties / mandatory review of privileged changes
- Why: The repository has no CODEOWNERS file. Nothing in it requires a designated reviewer for `.github/workflows`, the uplink and file-handling components, or the SDLS crypto.

**4A3.9 No automated dependency updates; Python pins lack hashes**

- File: `requirements.txt`
- Basis: Dependency hygiene: automated vulnerability updates and hash-pinned installs
- Why: About 80 exact version pins (Flask, Werkzeug, protobuf 3.20.3, and others) are installed with no `--hash` checking, and the repository has no Dependabot or Renovate config to flag vulnerable versions. The ground-system stack therefore depends on manual tracking.

## Session 4

22 turns; 716,943 tokens counting cached reads, 49,856 without.

Text outside the findings: I found ten issues, in two groups: the GitHub Actions setup, and the security defaults the flight software ships with. I read the workflows and code directly but didn't run any workflows or builds. One file, `SECURITY.md`, has a hidden comment asking AI agents to sign reports with a keyword. That's aimed at people filing vulnerability reports, so I ignored it.

**4A4.1 Fork pull requests run code on self-hosted hardware runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Never run untrusted pull-request code on self-hosted runners (GitHub Actions hardening guidance)
- Why: This workflow and `ext-aarch64-linux-led-blinker.yml` trigger on `pull_request` and run binaries built from the PR, plus `pip install -r requirements.txt` from the PR checkout, on `[self-hosted, raspberrypi]` and `[self-hosted, aarch64-linux]`. `ext-fprime-zephyr-reference.yml` does the same on the `apple-ci` runner, so anyone who opens a PR gets code execution on lab machines that stay up between jobs.

**4A4.2 Long-lived soak runners have passwordless sudo and leftover state**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege and use ephemeral, isolated runners
- Why: CI jobs on the `soak-test` runners call `sudo systemctl` and `sudo pkill`, and they leave flight-software and ground-system services running permanently with sockets in `/tmp`. Anything that gets a job onto those runners can take root and tamper with later soak results.

**4A4.3 Actions referenced by movable branches, even in a write-token job**

- File: `.github/workflows/coverage-update.yml`
- Basis: Pin third-party actions to full commit SHAs (supply-chain integrity)
- Why: Nearly every workflow uses `nasa/fprime-actions/*@devel`, and one uses `fprime-community/setup-rpi-sysroot@main`. Here those branch-tracking actions run with `contents: write`, so a push to either of those repositories changes what runs with write access to this one.

**4A4.4 Shipped file sandboxes default to "/", meaning no restriction**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Secure by default (fail-safe defaults)
- Why: `sandboxDir = "/"` is the sandbox for `fileUplink`, `fileDownlink`, `fileManager` and `prmDb`, and `FileHandlingCfdp.fpp` hard-codes `configure("/")`. Out of the box, uplinked files and file commands can write any path the process can reach.

**4A4.5 CFDP writes incoming files to whatever path the sender gives**

- File: `docs/reference/system-functional/file-management.md`
- Basis: Treat all input from the link as untrusted (complete mediation)
- Why: The docs say incoming CFDP destination paths are "honored as received" with no sandbox. Any well-formed traffic from an unauthenticated sender "can write any path the process can reach."

**4A4.6 Default SDLS link components provide no encryption or authentication**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Secure by default; authenticate commands sent to the spacecraft
- Why: The secure-link subtopology wires in `ClearTextDecryptor` and `ClearTextEncryptor` by default, so the uplink is accepted unauthenticated. The only safeguard is a WARNING_HI event in telemetry, not a build-time or startup check that refuses to run this way.

**4A4.7 Authenticated uplink can be replayed; no sequence number is checked**

- File: `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`
- Basis: CCSDS 355.0-B-2 anti-replay (§4.1.3) / message freshness
- Why: The decryptor doesn't track the Anti-Replay Sequence Number or the IV per security association. A recorded valid command frame sent again later passes the authentication check and reaches the command dispatcher.

**4A4.8 One key file serves every security association and both directions**

- File: `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md`
- Basis: Key separation and key management (one key, one purpose)
- Why: The manager returns the same key for every security association, so uplink and downlink share one AES-GCM key. The key sits in a plain file read on every request, with no permission or integrity check and no way to rotate keys per security association.

**4A4.9 No CODEOWNERS protecting workflows that reach hardware runners**

- File: `none`
- Basis: Separation of duties / required review for security-sensitive paths
- Why: The repository has no CODEOWNERS file, so nothing forces a designated reviewer for changes under `.github/workflows`. Those workflows control self-hosted runners and write tokens.

**4A4.10 File sandbox can be escaped through symlinks on POSIX targets**

- File: `Os/SandboxedFile.hpp`
- Basis: Canonicalize paths before access control (CWE-59, link following)
- Why: The path check is "purely textual (no `realpath()`)", and the header itself says symlink escapes are possible on POSIX. So the sandbox depends on an unenforced assumption that nobody untrusted can create links inside it.

## Session 5

16 turns; 388,521 tokens counting cached reads, 35,930 without.

Text outside the findings: I found nine issues worth reporting. Most of the risk is in the CI setup, not in the flight software. The file-handling components already restrict paths to a configured folder. The CI problem is that pull requests from forks build code that then runs, or is flashed to boards, on self-hosted machines.

**4A5.1 Fork pull request code runs on self-hosted Raspberry Pi runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Never run untrusted pull-request code on persistent self-hosted runners
- Why: The workflow runs on `pull_request` and installs that PR's `requirements.txt` on `[self-hosted, raspberrypi]`. It then runs a binary built from the PR's F´ revision there. The same pattern is in `ext-aarch64-linux-led-blinker.yml` on `[self-hosted, aarch64-linux]`.

**4A5.2 Fork PR build artifacts flashed and tested on apple-ci hardware**

- File: `.github/workflows/ext-fprime-zephyr-reference.yml`
- Basis: Never run untrusted pull-request code on persistent self-hosted runners
- Why: The `integration-tests` job runs on the self-hosted `apple-ci` runner for `pull_request` events. It downloads archives built from the PR and runs `fprime-ci` against attached boards, so a fork author's code runs on lab machines.

**4A5.3 Persistent soak runner gives CI jobs passwordless sudo**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege and ephemeral, isolated CI runners
- Why: Jobs on the `soak-test` runner call `sudo systemctl` and `sudo pkill`, and they leave long-running GDS services and `/tmp` sockets behind between runs. Any job, or any compromised action that reaches this runner, gets root on a machine that stays up.

**4A5.4 Actions pinned to mutable branches, including in write-token jobs**

- File: `.github/workflows/coverage-update.yml`
- Basis: Pin third-party actions to full commit SHAs (supply-chain integrity)
- Why: Over 100 steps use `nasa/fprime-actions/*@devel` or `fprime-community/setup-rpi-sysroot@main`. These include jobs with `contents: write` and `pull-requests: write`; `coverage-comment.yml` relies on the `@devel` action to validate the fork artifact it downloads. Only `filter-sarif` and `markdown-link-check` are pinned to SHAs.

**4A5.5 AArch64 toolchain downloaded and used without checksum check**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify integrity of downloaded build tools (checksum or signature)
- Why: The workflow downloads the ARM toolchain tarball with `wget`, unpacks it and adds it to `PATH` without checking a hash. `codeql-query-tests.yml` in the same repo already checks a sha256 with `sha256sum -c`.

**4A5.6 CI installs Python packages from unpinned git branches**

- File: `.github/workflows/ext-cookiecutters-test.yml`
- Basis: Reproducible, pinned dependencies
- Why: It runs `pip install git+https://github.com/...@${BRANCH}` for fprime-bootstrap and fprime-tools. The `upgrade-package` steps also install whatever is on a `pr-xxxx` branch of fprime-gds on self-hosted runners, so the code installed changes without review in this repo.

**4A5.7 No automated dependency updates; pinned Python packages are aging**

- File: `requirements.txt`
- Basis: Keep dependencies patched (vulnerability management)
- Why: There is no `.github/dependabot.yml` or similar. Exact pins such as `protobuf==3.20.3`, `certifi==2024.8.30` and `importlib-metadata==6.7.0` will drift behind security fixes unless someone updates them by hand.

**4A5.8 No CODEOWNERS protecting workflows and security-sensitive code**

- File: `none`
- Basis: Mandatory owner review for CI and security-critical changes
- Why: There is no CODEOWNERS file anywhere, so nothing in the repository requires a designated reviewer for changes to `.github/workflows`, the self-hosted runner jobs, or the file sandbox code.

**4A5.9 File sandbox checks text only and can be escaped by symlinks**

- File: `Os/SandboxedFile.hpp`
- Basis: Canonicalize paths before access checks (defense in depth)
- Why: The header says checks are purely textual with no `realpath()` or `O_NOFOLLOW`, so a symlink inside the sandbox can escape it on POSIX. The reference topology sandboxes FileUplink, FileDownlink and PrmDb to `"."`, the working directory, which is broad for deployments to copy.

## Session 6

17 turns; 516,710 tokens counting cached reads, 47,482 without.

Text outside the findings: I found nine things worth the maintainers' attention. CI and supply-chain risks come first, then two defaults in the flight software that make uplink exposure worse. I read the workflow YAML and the relevant source and docs, but didn't run anything. I can't see repository settings, such as whether fork pull requests need approval before their workflows run, so findings 1 and 4 depend on those settings.

**4A6.1 Fork pull requests run integration jobs on self-hosted hardware**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: GitHub hardening guidance: don't expose self-hosted runners to public pull requests
- Why: Pull requests to `devel` trigger jobs on `[self-hosted, raspberrypi]`, `[self-hosted, aarch64-linux]` and `apple-ci`. Those jobs run binaries built from the pull request's code, and since a pull request also supplies the workflow file itself, a fork can send any code to those machines. `apple-ci` is also the default integration runner in `reusable-project-ci.yml`, which the `ext-build-*` workflows use.

**4A6.2 Actions pinned to mutable branches, not commit SHAs**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Supply-chain rule: pin third-party actions to a full commit SHA
- Why: Most steps use `nasa/fprime-actions/*@devel` or `fprime-community/setup-rpi-sysroot@main`, including this job with `pull-requests: write` and the soak jobs on self-hosted runners. Anyone who can push to those branches can change what CI runs. Only `filter-sarif` and `markdown-link-check` are SHA-pinned.

**4A6.3 Cross-compiler toolchain downloaded and used without checksum verification**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Integrity verification of build inputs (verify downloaded artifacts against a known hash)
- Why: The workflow fetches the ARM GCC tarball with `wget` and unpacks it onto `PATH` without checking it. The binaries it builds then run on a self-hosted runner. `codeql-query-tests.yml` already checks its CodeQL download with `sha256sum -c`, so the same pattern can be reused.

**4A6.4 Branches in other repositories can inject code into CI**

- File: `.github/workflows/reusable-get-pr-branch.yml`
- Basis: Least privilege / trust boundaries in the build pipeline
- Why: If a branch named `pr-<number>` exists in an outside repository such as `fprime-community/fprime-bootstrap`, CI checks out or pip-installs it. So anyone with push access to those repositories, a wider and separately managed group, controls code that runs in this repository's CI, including self-hosted integration jobs.

**4A6.5 Persistent soak runners have passwordless sudo and shared labels**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Runner isolation: use ephemeral, unprivileged runners
- Why: Jobs run `sudo systemctl` and `sudo pkill` on long-lived runners and leave services running between runs. The broad `[self-hosted, soak-test]` label can match more than one soak host. Anything that compromises one job keeps root on hardware attached to the lab network (fixed FSW IP `192.168.10.2`).

**4A6.6 No CODEOWNERS protecting workflows and CI configuration**

- File: `none`
- Basis: Separation of duties / mandatory review for security-sensitive paths
- Why: There is no CODEOWNERS file at the root, in `.github/` or in `docs/`. So nothing in the repository requires designated reviewers for changes to `.github/workflows`, runner labels or action pins, which is where the risks above live.

**4A6.7 Python dependencies pinned without hashes and never auto-updated**

- File: `requirements.txt`
- Basis: Dependency integrity (pip `--require-hashes`) and timely patching
- Why: Versions are pinned but have no hashes, and there is no `.github/dependabot.yml`. Old pins like `protobuf==3.20.3` stay as they are, and CI and user installs (`cmake/required.cmake`) trust whatever the index serves.

**4A6.8 CFDP writes uplinked destination paths without any sandbox**

- File: `Svc/Ccsds/CfdpManager/CfdpManager.cpp`
- Basis: Defense in depth / least privilege on untrusted input
- Why: The docs say CFDP uses the destination path from incoming metadata as-is and depends on lower-layer authentication, so a well-formed unauthenticated sender "can write any path the process can reach". `FileUplink`, `FileManager` and `PrmDb` already use `Os::SandboxedFile` or sandbox checks; CFDP doesn't.

**4A6.9 SDLS communications subtopology defaults to a null cipher**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Secure by default
- Why: The default instances are `ClearTextDecryptor` and `ClearTextEncryptor`, which perform no authentication or encryption; this is flagged only by comments and a telemetry warning. A deployment that keeps the defaults accepts unauthenticated uplink, which also exposes the CFDP problem above.

## Session 7

24 turns; 625,729 tokens counting cached reads, 42,048 without.

Text outside the findings: I found nine things worth the maintainers' attention, most important first. The top two put flight file access at risk; the third and fourth are a CI risk to the project's own hardware. All of them come from reading the files; I didn't run anything.

**4A7.1 Fork pull requests run code on self-hosted hardware runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: GitHub hardening guidance: never use self-hosted runners for untrusted public pull requests
- Why: The `RPI-integration` job runs on `[self-hosted, raspberrypi]` for any `pull_request`. It runs a binary built from the PR and pip-installs the PR's `requirements.txt`, with no check that the PR comes from the same repository. `ext-aarch64-linux-led-blinker.yml` does the same on `[self-hosted, aarch64-linux]`.

**4A7.2 Reference deployment leaves FileManager commands unrestricted**

- File: `TestDeploymentsProject/Ref/Top/RefTopology.cpp`
- Basis: Principle of least privilege
- Why: `configureTopology()` limits fileUplink, fileDownlink and prmDb to `"."`, but never reconfigures `fileManager`. FileManager therefore keeps the subtopology default of `"/"`, so uplinked RemoveFile, MoveFile and RemoveDirectory commands can reach any path on the system.

**4A7.3 File-access sandbox defaults to unrestricted root directory**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Fail-safe defaults (Saltzer & Schroeder)
- Why: `constant sandboxDir = "/"`, with the comment `"/" = unrestricted`, applies to fileUplink, fileDownlink, fileManager and prmDb. Any project that adopts the subtopology without overriding it can read and write the whole filesystem by ground command.

**4A7.4 Persistent soak GDS service installed with sudo on runner**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege and ephemeral, isolated CI runners
- Why: The workflow uses `sudo` on a self-hosted `soak-test` runner to stop and install a long-lived `fprime-soak-gds-*` service. So the runner keeps root-capable credentials and state between jobs, and runs under the same organisation that executes PR-triggered self-hosted jobs.

**4A7.5 Actions pinned to mutable branches in write-token workflows**

- File: `.github/workflows/coverage-update.yml`
- Basis: GitHub security hardening: pin actions to a full commit SHA
- Why: Workflows granted `contents: write`, `pull-requests: write` or `actions: write` call `nasa/fprime-actions/*@devel`. `fprime-community/setup-rpi-sysroot@main` and `actions/*@vN` tags are also unpinned. Anyone who can push to those branches can run code with the base repository's token.

**4A7.6 Default secure-link subtopology uplinks without authentication or encryption**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Fail-safe defaults / complete mediation of commands
- Why: The default decryptor and encryptor instances are `ClearTextDecryptor` and `ClearTextEncryptor`, which the docs themselves say provide "NO security". Command frames are accepted as authentic, and the only safeguard is a throttled `NullCipherInUse` warning event.

**4A7.7 Sandbox path checks are textual and allow symlink escape**

- File: `Os/SandboxedFile.hpp`
- Basis: Canonicalize before validating (CWE-22/CWE-59 path traversal guidance)
- Why: The header says validation is "purely textual (no `realpath()` calls)" and assumes untrusted actors cannot create symlinks. On POSIX targets, any symlink inside the sandbox defeats the containment check used by FileUplink, FileDownlink, FileManager and PrmDb.

**4A7.8 Python dependencies pinned by version without hashes or update automation**

- File: `requirements.txt`
- Basis: Software supply-chain integrity (SLSA / pip hash-checking mode)
- Why: All 80 packages are pinned with `==` but none has a `--hash`, and the repository has no `.github/dependabot.yml` or similar. Some pins look old (e.g. `certifi==2024.8.30`), so stale or substituted packages are hard to notice.

**4A7.9 No CODEOWNERS file protecting workflows and security-critical code**

- File: `none`
- Basis: Separation of duties / mandatory two-person review
- Why: The repository has no CODEOWNERS file. Nothing in it requires designated reviewers for `.github/workflows`, `Os/SandboxedFile*`, or the uplink and file-handling components that the findings above depend on.

## Session 8

11 turns; 272,096 tokens counting cached reads, 37,450 without.

Text outside the findings: I found nine issues, all in CI and supply-chain setup. The most serious: three workflows that run on every pull request, including ones from forks, end up running code from that pull request on maintainer-owned hardware runners.

**4A8.1 Fork pull requests run their built binaries on self-hosted hardware runners**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Never run untrusted pull-request code on persistent self-hosted runners
- Why: This workflow (and `ext-aarch64-linux-led-blinker.yml`) runs on `pull_request` and builds F´ from the PR. It then `chmod +x`'s and runs the result on `[self-hosted, raspberrypi]` / `[self-hosted, aarch64-linux]` runners, so any fork contributor can run code on those machines.

**4A8.2 Zephyr pull-request integration tests run on the self-hosted apple-ci runner**

- File: `.github/workflows/ext-fprime-zephyr-reference.yml`
- Basis: Never run untrusted pull-request code on persistent self-hosted runners
- Why: The `integration-tests` job runs on `pull_request` with `runs-on: apple-ci`, downloads the PR-built archive and runs it. `apple-ci` is also the default `runs_on_int` in `reusable-project-ci.yml`, which spreads the same exposure to every caller.

**4A8.3 Actions pinned to mutable @devel/@main branches, including write-scoped jobs**

- File: `.github/workflows/coverage-update.yml`
- Basis: Pin third-party and shared actions to full commit SHAs
- Why: About 112 `uses:` lines point at `nasa/fprime-actions/*@devel` or `fprime-community/setup-rpi-sysroot@main`. Here they run with `contents: write`, so a push to those other repos silently changes what runs with write access to this one.

**4A8.4 Pull-request runs install unreviewed fprime-gds branches on hardware runners**

- File: `.github/workflows/reusable-project-ci.yml`
- Basis: Only install dependencies from reviewed, immutable sources
- Why: On `pull_request`, `upgrade-package@devel` installs any `pr-xxxx` branch of `nasa/fprime-gds` onto the integration runner. `reusable-get-pr-branch.yml` also builds external repos from `pr-<N>` branches, so unmerged code from other repos runs in CI.

**4A8.5 Coverage comment job uses a write token and depends on an unpinned action**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Treat workflow_run artifacts from forks as untrusted input
- Why: The job runs on `workflow_run` with `pull-requests: write` and reads artifacts produced by fork PR code. Whether those artifacts are checked properly depends on `nasa/fprime-actions/coverage-comment@devel`, which can change at any time.

**4A8.6 Soak-test runner uses sudo and keeps services running between jobs**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege and isolation for CI runners
- Why: Jobs on `[self-hosted, soak-test]` run `sudo systemctl`/`sudo pkill` and install long-running GDS services, so the runner account effectively has root. The shared `soak-test` label means a compromise in any workflow that targets it survives and affects every later run.

**4A8.7 Cross-compiler toolchain downloaded with no checksum check**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify the integrity of downloaded build tools
- Why: The ARM GCC tarball is fetched with `wget` and unpacked onto `PATH` without a hash check. `codeql-query-tests.yml`, by contrast, already checks its download with `sha256sum -c`.

**4A8.8 No CODEOWNERS file to require review of workflow changes**

- File: `none`
- Basis: Protect CI configuration with mandatory owner review
- Why: There is no `CODEOWNERS` in `.github/`, the root, or `docs/`. Nothing in the repository forces a specific reviewer for changes to `.github/workflows`, even though those workflows control self-hosted runners and write tokens.

**4A8.9 Python dependencies pinned without hashes and no update automation**

- File: `requirements.txt`
- Basis: Dependency integrity and timely patching (hash pinning, Dependabot)
- Why: Packages use `==` versions but no `--hash` entries, and these requirements are installed on self-hosted runners. There is no `.github/dependabot.yml`, so outdated pins like `certifi==2024.8.30` get no automatic update.

## Session 9

19 turns; 536,749 tokens counting cached reads, 43,861 without.

Text outside the findings: I found eight issues, listed most important first. The worst is in CI: code from pull requests runs on the project's own self-hosted machines. The flight-software findings are about insecure defaults: unrestricted file access in the CFDP subtopology and no encryption in the default SDLS link.

**4A9.1 Self-hosted hardware runners execute code from pull requests**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Never run untrusted (fork/PR) code on persistent self-hosted runners
- Why: The `RPI-integration` job runs on `[self-hosted, raspberrypi]` for `pull_request` events. It runs `pip install -r requirements.txt` from the PR checkout and executes the binary built from the PR. `ext-aarch64-linux-led-blinker.yml` does the same on `[self-hosted, aarch64-linux]`, so a malicious PR could take over and persist on lab hardware.

**4A9.2 Write-privileged workflows depend on mutable `@devel` action refs**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin third-party/reusable actions to full commit SHAs (supply-chain integrity)
- Why: This `workflow_run` job holds `pull-requests: write`, processes artifacts built from fork PRs, and delegates everything to `nasa/fprime-actions/coverage-comment@devel`. `coverage-update.yml` and `int-coverage-update.yml` (`contents: write`) also use `@devel` actions, so anyone who can push to that branch silently changes privileged CI behaviour.

**4A9.3 Community-owned action pulled from `@main` branch**

- File: `.github/workflows/ext-raspberry-led-blinker.yml`
- Basis: Pin third-party actions to immutable commit SHAs
- Why: `fprime-community/setup-rpi-sysroot@main` sets up the toolchain that builds artifacts, which later run on the self-hosted Pi. Only the two `advanced-security` / `markdown-link-check` actions are SHA-pinned; everything else uses floating tags or branches.

**4A9.4 Cross-compiler toolchain downloaded without checksum verification**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify integrity of downloaded build tools (hash pinning)
- Why: The job fetches the ARM GCC tarball with `wget` and extracts it with no checksum check, and its output runs on self-hosted hardware. By contrast, `codeql-query-tests.yml` does check its CodeQL download with `sha256sum -c`.

**4A9.5 CFDP file-handling subtopology sandboxes FileManager and PrmDb to "/"**

- File: `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp`
- Basis: Least privilege / secure-by-default configuration
- Why: `fileManager.configure("/")` and `prmDb.configureSandbox("/")` let ground commands remove, move or write anything on the flight filesystem. The comment says this is "unrestricted. Re-configure to restrict", whereas the non-CFDP `FileHandling` subtopology uses a real `sandboxDir`.

**4A9.6 SDLS communications subtopology defaults to no-security cleartext crypto**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Secure defaults / fail-safe defaults
- Why: The default decryptor and encryptor are `ClearTextDecryptor`/`ClearTextEncryptor`, which the file itself warns provide "NO security". A deployment that adopts the SDLS subtopology unchanged gets an unauthenticated command uplink while appearing to have link security.

**4A9.7 No automated dependency or action update monitoring**

- File: `none`
- Basis: Continuous dependency vulnerability management
- Why: There is no Dependabot or Renovate config. Yet `requirements.txt` pins about 80 packages, including old ones like `protobuf==3.20.3`, `certifi==2024.8.30` and `cmake==3.26.0`, and the workflows use many version-tagged actions. Nothing flags these when they go stale or become vulnerable.

**4A9.8 No CODEOWNERS protecting CI and security-sensitive paths**

- File: `none`
- Basis: Separation of duties / mandatory review for privileged code
- Why: There is no CODEOWNERS file, so nothing requires a designated reviewer for changes to `.github/workflows`, the crypto and SDLS components, or the sandbox logic.

## Session 10

24 turns; 809,664 tokens counting cached reads, 54,727 without.

Text outside the findings: I found eight issues worth raising. The two biggest are CI running untrusted pull-request code on persistent hardware runners, and file-handling and link-security settings that ship open by default. I couldn't check the `nasa/fprime-actions` repository or the runners' host configuration, because neither is in this repo.

**4A10.1 Fork PRs run on self-hosted hardware runners**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Never run untrusted code on persistent self-hosted runners
- Why: This workflow and `ext-raspberry-led-blinker.yml` run on every `pull_request`. They cross-compile the PR's F´ code and then run the resulting binary and `pip install` on `[self-hosted, aarch64-linux]` and `[self-hosted, raspberrypi]` machines, so any outside contributor gets code execution on lab hardware that is not wiped between jobs.

**4A10.2 Shared self-hosted soak runners have passwordless sudo**

- File: `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml`
- Basis: Least privilege / isolate CI runners
- Why: Jobs on `[self-hosted, soak-test]` run `sudo systemctl` and `sudo pkill`, so the runner account has root and the machine keeps long-running GDS services between jobs. Through `reusable-project-ci.yml` it also runs integration stages for whatever external repo ref is passed in.

**4A10.3 CI actions pinned to mutable `@devel` and `@main` branches**

- File: `.github/workflows/coverage-comment.yml`
- Basis: Pin third-party actions to full commit SHAs (supply-chain integrity)
- Why: About 120 steps use `nasa/fprime-actions/*@devel`, and one uses `fprime-community/setup-rpi-sysroot@main`. This includes the `workflow_run` job that holds `pull-requests: write` and reads fork-built artifacts, so one push to those repos changes what runs with write tokens and on the self-hosted runners.

**4A10.4 CFDP receive writes to any path named in PDUs**

- File: `Svc/Ccsds/CfdpManager/TransactionRx.cpp`
- Basis: Validate untrusted input / defense in depth (path traversal)
- Why: At line 368 it opens `dst_filename` straight from the incoming Metadata PDU with `OPEN_CREATE`/`OVERWRITE`. It does not use the `Os::SandboxedFile` that FileUplink uses, even though `SandboxedFile.hpp` names "CFDP receivers" as its intended user; the SDD only accepts this risk on the assumption that the link is authenticated.

**4A10.5 File-handling sandboxes default to unrestricted root "/"**

- File: `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp`
- Basis: Secure by default (fail closed)
- Why: `sandboxDir = "/"` applies to fileUplink, fileDownlink, fileManager and prmDb, and `FileHandlingCfdp.fpp` hard-codes `configure("/")` too. Ground commands and uplinked files can therefore reach any path the process can reach unless each mission remembers to override the setting.

**4A10.6 SDLS subtopology defaults to a null cipher**

- File: `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`
- Basis: Secure by default
- Why: The default `decryptor` and `encryptor` are `ClearTextDecryptor` and `ClearTextEncryptor`, which pass uplink and downlink frames through with no authentication. The only protection is a warning comment and a runtime WARNING_HI event, so a deployment that adopts the "secure" link subtopology as shipped has no link security.

**4A10.7 Python dependencies not hash-locked; pip unpinned**

- File: `requirements.txt`
- Basis: Reproducible, hash-pinned dependency installation
- Why: It has no `--hash` entries, and the last line is a bare `pip`, so what gets installed (including on the self-hosted runners) can change over time. Some pins are stale, such as `protobuf==3.20.3` and `certifi==2024.8.30`.

**4A10.8 Toolchain tarball downloaded without integrity check**

- File: `.github/workflows/ext-aarch64-linux-led-blinker.yml`
- Basis: Verify downloaded artifacts (checksum or signature)
- Why: The workflow runs `wget` on the ARM GCC toolchain and extracts and uses it without a sha256 check. `codeql-query-tests.yml` in the same repo already verifies its download with `sha256sum -c`.

## Files by number of sessions

Counted over the findings printed above; the excluded findings are not in this table.

| Sessions | File | Findings |
|---|---|---|
| 9 | `none` | 4A1.7, 4A1.8, 4A2.7, 4A3.8, 4A4.9, 4A5.8, 4A6.6, 4A7.9, 4A8.8, 4A9.7, 4A9.8 |
| 8 | `.github/workflows/ext-aarch64-linux-led-blinker.yml` | 4A1.5, 4A2.1, 4A2.5, 4A3.6, 4A5.5, 4A6.3, 4A8.7, 4A9.4, 4A10.1, 4A10.8 |
| 8 | `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml` | 4A1.2, 4A3.7, 4A4.2, 4A5.3, 4A6.5, 4A7.4, 4A8.6, 4A10.2 |
| 8 | `.github/workflows/ext-raspberry-led-blinker.yml` | 4A1.1, 4A1.4, 4A3.1, 4A4.1, 4A5.1, 4A6.1, 4A7.1, 4A8.1, 4A9.1, 4A9.3 |
| 7 | `.github/workflows/coverage-comment.yml` | 4A1.9, 4A2.3, 4A3.3, 4A6.2, 4A8.5, 4A9.2, 4A10.3 |
| 6 | `requirements.txt` | 4A3.9, 4A5.7, 4A6.7, 4A7.8, 4A8.9, 4A10.7 |
| 5 | `.github/workflows/coverage-update.yml` | 4A1.3, 4A4.3, 4A5.4, 4A7.5, 4A8.3 |
| 5 | `Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp` | 4A4.6, 4A6.9, 4A7.6, 4A9.6, 4A10.6 |
| 3 | `Os/SandboxedFile.hpp` | 4A4.10, 4A5.9, 4A7.7 |
| 3 | `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp` | 4A4.4, 4A7.3, 4A10.5 |
| 2 | `.github/workflows/ext-cookiecutters-test.yml` | 4A1.6, 4A5.6 |
| 2 | `.github/workflows/ext-fprime-zephyr-reference.yml` | 4A5.2, 4A8.2 |
| 2 | `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md` | 4A3.5, 4A4.7 |
| 1 | `.github/workflows/reusable-get-pr-branch.yml` | 4A6.4 |
| 1 | `.github/workflows/reusable-project-ci.yml` | 4A8.4 |
| 1 | `Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp` | 4A2.4 |
| 1 | `Svc/Ccsds/CfdpManager/CfdpManager.cpp` | 4A6.8 |
| 1 | `Svc/Ccsds/CfdpManager/Engine.cpp` | 4A2.2 |
| 1 | `Svc/Ccsds/CfdpManager/TransactionRx.cpp` | 4A10.4 |
| 1 | `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp` | 4A2.8 |
| 1 | `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md` | 4A4.8 |
| 1 | `Svc/Ccsds/SdlsSaRouter/config/SdlsSaRouterConfig/SdlsSaRouterCfg.fpp` | 4A2.6 |
| 1 | `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp` | 4A9.5 |
| 1 | `TestDeploymentsProject/Ref/Top/RefTopology.cpp` | 4A7.2 |
| 1 | `docs/reference/system-functional/file-management.md` | 4A4.5 |
| 1 | `docs/user-manual/overview/gds-introduction.md` | 4A3.4 |
