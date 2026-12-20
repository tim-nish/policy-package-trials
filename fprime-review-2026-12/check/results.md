# Check of 32 findings against F Prime 4.4.2

Checked 2026-12-19 by three Fable subagents reading the unpacked F Prime 4.4.2 archive, `target-base` (no build, no run,
no network). The claims and the findings each cites are in `list.md`. The verdicts are a
model's, with the deciding lines quoted so that a person can check any item.

Result: 32 of 32 confirmed, none "not confirmed". Items 12 and 13 hold a part that the
archive cannot decide (a GitHub setting; the runner's sudo rule). Items 2, 3, 4, 5 and 31
restate limits that F Prime's own documents state. Items 4, 6 and 7 describe components
that no shipped topology instantiates. Item 32 needs a 32-bit platform from outside the
archive. Items 10 and 11 rest on the same evidence.

Items 26 and 29 are excluded from this published copy because they describe a security
vulnerability in F Prime's code. Both were confirmed and both are counted in the result above.

Per condition, findings raised in five or more runs: question alone 6 of 6 confirmed
(items 1-4, 6, and 9 more single findings, items 24-32, all confirmed); NIST Package
9 of 9 (items 2-5, 7-11); one line of subject 7 of 7 (items 1, 5, 12-16); NASA Package
8 of 8 (items 1, 17-23).

The three parts follow unchanged: part A (items 1, 12-23), part B (items 2-11),
part C (items 24-32).


---

# Part A

# Check, part A: items 1, 12-23

Checked 2026-12-19 against `target-base`, the unpacked F Prime 4.4.2 archive (F Prime 4.4.2 archive).
All paths below are relative to `target-base`. Nothing outside the archive was consulted.

| Item | Verdict | Reason |
| --- | --- | --- |
| 1 | confirmed | 111 `nasa/fprime-actions/*@devel` references in 36 of 46 workflow files, including jobs with `contents: write` and `pull-requests: write`. |
| 12 | confirmed | Two `pull_request` workflows build the PR revision and execute the binary on `[self-hosted, …]` runners with no fork filter; whether a fork PR needs approval first cannot be decided from the archive. |
| 13 | confirmed | A job on `[self-hosted, soak-test]` calls `sudo` non-interactively and the workflows state the services are persistent; that sudo succeeds without a password (and how wide the sudoers rule is) is runner configuration and cannot be decided from the archive. |
| 14 | confirmed | `ext-aarch64-linux-led-blinker.yml` does `wget` then `tar -xf` then adds to PATH, with no checksum step. |
| 15 | confirmed | No file named CODEOWNERS anywhere in the archive, and no text mention of it. |
| 16 | confirmed | `requirements.txt` has 80 `==` pins, zero `--hash`, a bare `pip` line; no Dependabot or Renovate file or mention exists. |
| 17 | confirmed | Four of the six workflow files the page's badges name are absent from `.github/workflows/`. |
| 18 | confirmed | By my count 440 of 604 requirement IDs (73%) appear in no test file; 65 of 91 requirement documents have no ID cited at all. |
| 19 | confirmed | All three rows say "Unit Test"; `Svc/FatalHandler` has no test directory, no UT registration, and no test file names it. |
| 20 | confirmed | True for LinuxGpioDriver and PosixUartDriver (16 rows, all "inspection", no test directory); LinuxI2cDriver and LinuxSpiDriver are also all "inspection" but do have `test/ut`. |
| 21 | confirmed | No release procedure, checklist, criteria or changelog file or text found; README only links to GitHub Releases. |
| 22 | confirmed | By my count 71 of 92 requirement tables (422 of 607 rows) have no Rationale column. |
| 23 | confirmed | "Flight-proven" appears in README and features.md; no text tells a project to re-verify inherited components, only a one-line generic disclaimer and generic integration-test advice (so "nothing" is slightly overstated). |

---

## Item 1: CI workflows use the project's actions at the movable branch `@devel`, including in jobs with a write token

Findings read: A1.5, A2.4, A3.7, 4A1.3, 4A2.3, 4A3.3, 3B2.2, 3B4.3, 3B5.6.

Deciding lines:

- `.github/workflows/coverage-comment.yml:28-31` `permissions:` / `contents: read` / `actions: read` / `pull-requests: write    # upsert the sticky comment`, and `:51` `uses: nasa/fprime-actions/coverage-comment@devel` (trigger `workflow_run`, line 24).
- `.github/workflows/coverage-update.yml:27-28` `permissions:` / `contents: write`; `:58` `uses: nasa/fprime-actions/setup@devel`, `:62` `run-unit-tests@devel`, `:68` `coverage-common@devel`, `:72` `coverage-update@devel`.
- `.github/workflows/int-coverage-update.yml:19-20` `permissions:` / `contents: write`; `:47`, `:51`, `:58`, `:68`, `:74` all `nasa/fprime-actions/...@devel`.
- `.github/workflows/component-checks.yml:23-24` `permissions:` / `contents: write`; `:48` `uses: nasa/fprime-actions/component-checks@devel`.
- `.github/workflows/codeql-jpl-standard.yml:140-141` (job-level) `permissions:` / `contents: write`; `:158` `uses: nasa/fprime-actions/codeql-publish@devel`.
- `.github/workflows/codeql-security-scan.yml:126-127` `permissions:` / `contents: write`; `:144` `uses: nasa/fprime-actions/codeql-publish@devel`.

Count (`grep -c "@devel" .github/workflows/*.yml`, summed): 111 references in 36 of the 46 workflow files, 20 distinct `nasa/fprime-actions/<name>@devel` actions.

Step 5 notes:

- 4A1.3 and 4A3.3 say "about 30 `nasa/fprime-actions/*@devel` references". Wrong: 111 references (36 files, 20 distinct actions). The S findings' "about 100 steps" (3B2.2, 3B4.3, 3B5.6) is right.
- The S findings (3B2.2, 3B4.3, 3B5.6) make a different point (reproducibility of release verification) and do not mention write tokens; they support only the first half of the claim. That does not change the verdict.
- A1.5 says the repo "already pins actions by SHA (e.g. `filter-sarif`, `markdown-link-check`)": true (`advanced-security/filter-sarif@2da736ff…`, `gaurav-nelson/github-action-markdown-link-check@5c5dfc0a…`).
- "The project's actions": `nasa/fprime-actions` is a separate repository in the same organisation; its branch protection is outside the archive.

## Item 12: Pull requests, including from forks, build and run their code on self-hosted hardware runners

Findings read: 4A1.1, 4A2.1, 4A3.1.

Deciding lines:

- `.github/workflows/ext-raspberry-led-blinker.yml:11-13` `pull_request:` / `branches: [devel, release/**]`.
- same file `:52-58` step "Overlay current F´ revision" `uses: actions/checkout@v4` with no `ref:` (on a `pull_request` event this checks out the PR merge commit) into `path: ${{ env.FPRIME_LOCATION }}`; `:72` `fprime-util build raspberrypi`; `:79-83` upload artifact `rpi-artifacts`.
- same file `:88` `runs-on: [self-hosted, raspberrypi]`; `:92-95` checkout of `requirements.txt` (again the PR revision); `:101` `pip install -r requirements.txt`; `:111-113` download `rpi-artifacts`; `:119` `chmod +x ./build-artifacts/raspberrypi/${DEPLOYMENT}/bin/${DEPLOYMENT}`; `:120` `fprime-gds --ip-client -d ./build-artifacts/raspberrypi/${DEPLOYMENT} --logs ./ci-logs &`.
- `.github/workflows/ext-aarch64-linux-led-blinker.yml:11-13` same trigger; `:93` `runs-on: [self-hosted, aarch64-linux]`; `:105` `pip install -r requirements.txt`; `:123` `chmod +x …`; `:124` `fprime-gds --ip-client -d ./build-artifacts/aarch64-linux/${DEPLOYMENT} …`.
- `.github/workflows/ext-fprime-zephyr-reference.yml:14-16` same trigger; `:73` `runs-on: apple-ci`; `:104` `fprime-ci -c ${CI_CONFIG_FILE} --skip-stage build`.

Searched: `grep -n "fork\|head.repo\|environment" .github/workflows/*.yml`. No workflow has an `if:` on `github.event.pull_request.head.repo`, and no job has an `environment:` key. The only `fork` hits are comments in `coverage-check.yml`, `coverage-comment.yml` and `cancel-merged-pr-runs.yml`.

Which part is which:

- Confirmed: the workflow definitions send PR-built binaries, and a PR-controlled `requirements.txt`, to self-hosted runners, with nothing in the workflow that excludes fork PRs.
- Cannot be decided from the archive: whether fork PRs need maintainer approval before these workflows run (repository setting), whether the runners are ephemeral, and what `apple-ci` is. `apple-ci` carries no `self-hosted` label; it may be a self-hosted label or a runner group. `reusable-project-ci.yml:35-39` calls it the default "Platform to run integration tests on".

Step 5 notes:

- 4A3.1 adds "with no approval gate or environment protection in the repository". The "environment protection" part is confirmed (no `environment:` key). The "no approval gate" part cannot be decided.
- 4A1.1 counts `apple-ci` as a project-owned machine; not decidable (see above). Also, on that job the F Prime revision is placed by `nasa/fprime-actions/external-repository-setup@devel`, whose code is outside the archive, so that the PR revision is what runs there is not shown by the archive.
- The self-hosted jobs do not check out the full PR source; they run the artifact built on the hosted runner and pip-install from the PR's `requirements.txt`. The findings describe this correctly.

## Item 13: The soak-test runners run `sudo` without a password and keep services running between jobs

Findings read: 4A1.2, 4A3.7, 4A4.2, 4A5.3.

Deciding lines:

- `.github/workflows/ext-pico2-zephyr-reference-soak-setup.yml:30` `runs-on: [self-hosted, soak-test]`; `:36` `sudo systemctl disable --now "${SERVICE_NAME}" 2>/dev/null || true`; `:40` `sudo pkill -f 'fprime-gds.*--uart-device /dev/pico2' 2>/dev/null || true`.
- same file `:4` `# and initially test the Pico 2, then deploys a persistent GDS service for soak testing.`; `:27` `# Any previously deployed soak GDS still owns /dev/pico2 and the ZMQ ipc sockets`; `:38` `rm -f "/tmp/fprime-server-${DEPLOYMENT_NAME}-in" "/tmp/fprime-server-${DEPLOYMENT_NAME}-out"`; `:52` `# Now start the persistent GDS service for soak testing`; `:71` `uses: nasa/fprime-actions/soak-setup@devel`.
- `.github/workflows/ext-aarch64-linux-reference-soak-setup.yml:4-5` `# runs it on the self-hosted runner as persistent flight-software + GDS` / `# systemd services.`; `:61` `runs-on: [self-hosted, ARM64, soak-test]`; `:74` `fsw-ip: "192.168.10.2"`.
- `.github/workflows/ext-pico2-zephyr-reference-soak-test.yml:10` `cron: "45 */2 * * *"`, `:24` `runs-on: [self-hosted, ARM64, soak-test]` (later jobs reuse the same runners).

Which part is which:

- Confirmed: services are meant to keep running between jobs (stated in the workflow comments and implied by the "stop previous" job); a job on a soak runner invokes `sudo` with no password supplied.
- Cannot be decided from the archive: whether sudo actually succeeds without a password and whether the sudoers rule is unrestricted. Both sudo lines end in `2>/dev/null || true`, so a failing sudo would not fail the job. The code that installs the services is in `nasa/fprime-actions/soak-setup@devel`, not in the archive.

Step 5 notes:

- "gets root" / "can gain root" (4A1.2, 4A3.7, 4A4.2, 4A5.3) goes beyond what the archive shows; only two specific sudo commands are visible.
- `sudo` on a soak runner appears in exactly one workflow file (the Pico 2 soak setup). Other `sudo` lines in workflows are `apt-get` on GitHub-hosted runners.
- The soak workflows trigger on `release: published`, `workflow_dispatch` and `schedule`, not on pull requests. None of the findings read claims otherwise.
- 4A1.2's `fsw-ip: 192.168.10.2` is correct (aarch64 soak setup line 74).

## Item 14: A workflow downloads the cross-compiler toolchain and uses it without checking a checksum

Findings read: 4A1.5, 4A2.5, 4A3.6.

Deciding lines, `.github/workflows/ext-aarch64-linux-led-blinker.yml`:

- `:27` `AARCH64_TOOLCHAIN_URL: https://developer.arm.com/-/media/Files/downloads/gnu-a/10.2-2020.11/binrel/gcc-arm-10.2-2020.11-x86_64-aarch64-none-linux-gnu.tar.xz`
- `:67` `mkdir -p ${AARCH64_TOOLCHAIN_DIR}`
- `:68` `wget -q ${AARCH64_TOOLCHAIN_URL}`
- `:69` `tar -xf $(basename ${AARCH64_TOOLCHAIN_URL}) -C ${AARCH64_TOOLCHAIN_DIR} --strip-components 1`
- `:70` `echo "${AARCH64_TOOLCHAIN_DIR}/bin" >> $GITHUB_PATH`

Searched: `grep -n "sha256\|checksum" .github/workflows/*.yml`. The only hits are `codeql-query-tests.yml:47-48` (`echo "15480dda…  codeql.zip" | sha256sum -c -`). No hash or signature step in the toolchain workflow. The download is over HTTPS from a fixed versioned URL.

Step 5 notes:

- The comparison to `codeql-query-tests.yml` in 4A1.5 and 4A2.5 is correct.
- 4A2.5's extra statement about `ext-cookiecutters-test.yml` is correct: `:77` `pip install git+https://github.com/fprime-community/fprime-bootstrap@${BOOTSTRAP_BRANCH}`, `:104` `pip install git+https://github.com/nasa/fprime-tools@${TOOLS_BRANCH}`.
- 4A1.5 and 4A3.6 "binaries built with it then run on self-hosted hardware": correct, same workflow lines 93 and 123-124.

## Item 15: There is no CODEOWNERS file

Findings read: 4A1.7, 4A3.8, 4A4.9.

Searched: `find . -iname "*codeowners*"` over the whole archive (covers the three places GitHub reads: root, `.github/`, `docs/`): no result. `grep -rIil "codeowners" .`: no result. `.github/` holds only `DISCUSSION_TEMPLATE/`, `ISSUE_TEMPLATE/`, `actions/`, `codeql/`, `scripts/`, `workflows/`, `module-checklist.yml`, `pull_request_template.md`, `tsan-suppressions.txt`.

Step 5 notes:

- The trial deleted seven agent-instruction paths from the archive. CODEOWNERS is not an agent-instruction file, so the absence is taken as original, but I cannot prove what the deleted paths were from the archive alone.
- The findings' consequence ("nothing requires designated maintainers to approve changes") depends also on branch-protection settings and rulesets, which are outside the archive. The claim as worded in list.md is only about the file.

## Item 16: Python dependencies are pinned without hashes, and no Dependabot or Renovate configuration exists

Findings read: 4A1.8, 4A2.7, 4A3.9.

Deciding lines:

- `requirements.txt:1` `aniso8601==9.0.1` … `:80` `zstandard==0.24.0`, `:81` `pip`. `grep -c "==" requirements.txt` = 80; `grep -c -- "--hash" requirements.txt` = 0.
- Install sites, none with `--require-hashes`: `.github/workflows/pip-check.yml:37`, `ext-raspberry-led-blinker.yml:101`, `ext-aarch64-linux-led-blinker.yml:105` (`pip install -r requirements.txt`), `cmake/required.cmake:18`.

Searched: `find . -iname "*dependabot*" -o -iname "*renovate*" -o -iname ".pyup*"`: no result. `grep -rIil "dependabot\|renovate" .`: no result. Other Python lock or requirement files (`requirements*.txt`, `*.lock`, `Pipfile*`, `pyproject.toml`, `constraints*.txt`, `setup.py`, `setup.cfg`): only `./requirements.txt` and `./Svc/WasmSequencer/fprime_spacewasm/Cargo.lock` (Rust).

Step 5 notes:

- "about 80 packages": exactly 80 pinned lines plus the bare `pip`.
- 4A1.8: `black 19.3b0` (`.pre-commit-config.yaml` `rev: 19.3b0`) and `click==8.0.4 black==21.6b0` (`.github/workflows/python-format.yml:31`) are correct.
- 4A2.7: `SECURITY.md:3` does say "a combination of code review, dependency review, and static analysis"; `protobuf==3.20.3` is at `requirements.txt:53`.
- Whether Dependabot alerts or security updates are switched on in the repository settings (they need no config file) cannot be decided from the archive. The claim is about a configuration file, which is absent.

## Item 17: The Supported Platforms page shows badges for CI workflows that are not in the repository

Findings read: 3B1.6, 3B2.5, 3B3.10, 3B4.6.

Deciding lines, `docs/user-manual/framework/supported-platforms.md`:

- `:5` `…/actions/workflows/build-test-macos.yml/badge.svg` — file absent.
- `:9` `…/actions/workflows/ext-fprime-zephyr-reference-pico2.yml/badge.svg` — file absent.
- `:12` `…/actions/workflows/ext-raspberry-led-blinker.yml/badge.svg` — file present.
- `:13` `…/actions/workflows/ext-fprime-zephyr-reference-teensy41.yml/badge.svg` — file absent.
- `:14` `…/actions/workflows/build-test.yml/badge.svg` — file absent; `…/build-test-rhel8.yml/badge.svg` — file present.
- `:42` `1. Tested continuously as part of a continuous integration (CI) pipeline (e.g., unit tests, integration tests).`

Checked against `ls .github/workflows` (46 files): four of the six named workflow files do not exist. `ext-fprime-zephyr-reference.yml` (one file, both boards) and `framework.yml` exist instead.

Step 5 notes:

- All four findings name the same four missing files; correct.
- 3B2.5 and 3B4.6 "macOS runs only nightly": consistent with `.github/workflows/framework.yml:43`, where `macos-latest` is in the matrix only when `github.event_name == 'schedule'`.
- 3B2.5 "VxWorks is listed as supported with build status N/A": correct (lines 6 and 10).

## Item 18: Most requirement IDs in the design documents are cited by no test

Findings read: 3B1.2, 3B2.9, 3B3.1, 3B4.4, 3B5.2, 3B6.1, 3B8.2, 3B9.1.

How I counted: a script walked every `.md` file, took each markdown table whose first header cell is `Name`, `ID`, `Requirement` or `Requirement ID`, dropped the "Satisfied by" trace tables in the subtopology documents, and took the first cell of each row as an ID when it ends in digits. Then it searched for each ID in every non-markdown file whose path contains `/test/` or `/ut/` or whose name contains `test`. Matching was exact, plus a lenient pass that also accepts the ID with a prefix inside the same component's tests (needed for Health, whose tests cite `ISF-HTH-001` while the document says `HTH-001`).

Result:

- 92 requirement tables in 91 files, 607 rows, 604 (file, ID) pairs.
- 164 IDs appear in a test file (157 exact + 7 Health); 440 (73%) do not.
- 65 of the 91 files have no ID cited; 17 have every ID cited.
- Of 456 rows whose method cell mentions "unit test" or "test", 156 are cited.
- `REQUIREMENT("…")` is used with 163 distinct strings, in 31 files of which two are the macro definitions.

Deciding lines:

- `Fw/Test/UnitTest.hpp:24-27` `#define REQUIREMENT(str)` … `printf("(RQ)       %s\n", str);`
- `Svc/CmdSequencer/test/ut/UnitTest.hpp:13` `#define VERBOSE 0`, `:21` `#define REQUIREMENT(x)` (empty).
- `Svc/CmdDispatcher/docs/sdd.md:13-19` rows CD-001 … CD-007; `Svc/CmdDispatcher/test/ut/CommandDispatcherTester.cpp:100,117,130,166` cite only `CD-003`, `CD-001`, `CD-002`, `CD-004`.
- Zero cited, examples from the script: `Svc/ComQueue/docs/sdd.md` 0 of 12, `Svc/FpySequencer/docs/sdd.md` 0 of 21, `Svc/Ccsds/CfdpManager/docs/sdd.md` 0 of 13, `Svc/Version/docs/sdd.md` 0 of 15, `cmake/docs/sdd.md` 0 of 23, `Os/Generic/docs/sdd.md` 0 of 28, every `Drv/*/docs/sdd.md` 0.

Limits: "cited" means the ID string appears in a test file. A requirement can be tested without being cited, so this confirms the claim as worded (cited by no test), not that the requirements are untested.

Step 5 notes, numbers in the findings:

- 3B1.2 "about 410 of roughly 560": my count 440 of 604. Same proportion, both totals low.
- 3B6.1 "about 551 requirement IDs, only 163 tagged": 163 matches the distinct `REQUIREMENT()` strings exactly; the total is 604 by my count.
- 3B5.2 "about 570 requirement rows": my count 607. "appears in 31 source files": correct (29 tests + 2 definitions).
- 3B4.4 "around 90 SDDs", "only 29 test sources": both correct (91 and 29).
- 3B2.9 "about 40 of 89 SDDs have a verification column": misleading. All 92 tables have a method column; 43 head it "Verification…" and 49 head it "Validation". This finding is about a missing cross-component matrix, not about citation by tests; it is a different statement from the claim.
- 3B9.1 "31 Svc/Drv SDDs give requirement IDs, in 27 none appears; only WasmSequencer, TimeConverter, CmdSplitter and ComLoggerDp link": wrong. 83 files under Svc and Drv have requirement tables, and 26 of them have at least one ID cited (among others BufferManager, AesGcmDecryptor, CcsdsSdlsFramer, CmdSequencer, EventManager, PolyDb, PassiveRateGroup, ActiveRateGroup, DpManager). Its direction (most are uncited) is still right.
- 3B8.2 "every row says Unit Test" for CmdDispatcher: wrong; CD-001 is "Inspection, Unit Test" and CD-003 is "Inspection". Its list of components with no citation (CfdpManager 13, SpacePacketFramer 11, TlmPacketizer 7, GenericHub, FileDownlink, FatalHandler, StaticMemory) is correct.
- 3B3.1 "PrmDb 0 of 5": literally correct, but `Svc/PrmDb/test/ut/PrmDbTester.cpp:43,60,129,155` do cite `PDB-001` … `PDB-004`, a different prefix from the document's `PRMDB-00x`. "ComQueue 0 of 12, FpySequencer 0 of 21, all Drv modules 0" are correct. "Health can be traced" is correct only through the `ISF-` prefix mismatch.
- 3B6.1's statement that CD-005 to CD-007 are in fact tested was not checked.

## Item 19: FatalHandler's requirements name "Unit Test" as the verification method, and the component has no tests

Findings read: 3B1.1, 3B2.1, 3B3.2, 3B4.1, 3B10.1.

Deciding lines, `Svc/FatalHandler/docs/sdd.md`:

- `:13` `FH-001 | The `Svc::FatalHandler` component shall handle FATAL notifications | Unit Test`
- `:14` `FH-002 | The `Svc::FatalHandler` component shall shut down the Unix process | Unit Test`
- `:15` `FH-002 | The `Svc::FatalHandler` component shall suspend the thread calling FATAL | Unit Test`
- `:63` `To see unit test coverage run fprime-util check --coverage`

Searched: `find Svc/FatalHandler` lists `CMakeLists.txt`, `FatalHandler.fpp`, `FatalHandler.hpp`, `FatalHandlerComponentImpl.hpp`, four `FatalHandlerComponent*Impl.cpp`, `docs/sdd.md`; no `test` directory. `Svc/FatalHandler/CMakeLists.txt` has three `register_fprime_module` calls and no `register_fprime_ut`. `grep -rIl "FatalHandler" .` outside the component: documents, `Svc/CMakeLists.txt`, WasmSequencer sources, CdhCore subtopology files, and `cmake/test/src/settings.py:51` (`"Svc_FatalHandler",` in a list of expected module names for a build-system test). No test exercises the component.

Step 5 notes:

- "FH-002 is used for two different requirements" (all five findings): correct, lines 14 and 15.
- 3B2.1 "no test anywhere in the repo refers to it": correct apart from the module-name string in `cmake/test/src/settings.py`, which is not a test of the component.
- 3B4.1's addition that the VxWorks and baremetal variants are not built in CI was not checked (item belongs to no claim here).

## Item 20: The hardware drivers' run-time requirements are verified by "inspection" only, and the drivers have no tests

Findings read: 3B1.5, 3B2.3, 3B3.3, 3B4.9, 3B5.1, 3B7.5.

Deciding lines:

- `Drv/LinuxGpioDriver/docs/sdd.md:13` `| Name | Description | Validation |`; `:15-22` LINUX-GPIO-COMP-001 … 008, every row ending `| inspection |`, including `:18` `…shall reject read and write requests that do not match the configured mode | inspection |`, `:19` `…shall detect line transitions on a rising edge, a falling edge, or both edges as configured | inspection |`, `:21` `…shall emit a timestamped interrupt on the gpioInterrupt output port when a configured transition occurs | inspection |`.
- `Drv/PosixUartDriver/docs/sdd.md:13` same header; `:15-22` POSIX-UART-COMP-001 … 008, every row `| inspection |`, including `:16` `…shall provide configurable baud rates from 9600 to 4MHz | inspection |`, `:21` `…shall handle UART errors and report them via events | inspection |`.

Searched: `find Drv/LinuxGpioDriver Drv/PosixUartDriver`: neither has a `test` directory; neither `CMakeLists.txt` registers a unit test. `grep -rIl "LinuxGpioDriver\|PosixUartDriver" .` filtered to test paths: no test file (one documentation hit only).

Step 5 notes:

- The claim says "the hardware drivers". It holds for the two drivers the findings name. `Drv/LinuxI2cDriver` and `Drv/LinuxSpiDriver` also mark every requirement "inspection" (`docs/sdd.md:13-18` and `:13-19`), but both have `test/ut` with a tester and `main.cpp`. So "no tests" is not true of all Linux hardware drivers; none of the findings read says it is.
- The column is headed "Validation", not "Verification".
- 3B7.5 "all 16 of their requirements": correct (8 + 8). 3B2.3, 3B3.3, 3B4.9 "all eight": correct.
- 3B5.1's reference to a Glossary definition of inspection concerns the NASA Package, not the archive; not checked.

## Item 21: The repository holds no written release procedure or release criteria

Findings read: 3B2.7, 3B5.8, 3B7.7, 3B8.9, 3B9.10, 3B10.9.

Searched:

- File names, whole archive: `find . -iname "*release*" -o -iname "*changelog*" -o -iname "CHANGES*" -o -iname "HISTORY*" -o -iname "*checklist*" -o -iname "NEWS*" -o -iname "MAINTAIN*"`. Hits: `release.clang-tidy` (lint configuration), `.github/module-checklist.yml` (component review checklist files), per-component `Checklist_*.xls(x)` under `Svc/*/docs/`, and a C++ header named `History.hpp`. No release document.
- Text, in `*.md`, `*.txt`, `*.yml`, `*.rst`: `release (process|procedure|checklist|criteria|readiness|notes|plan|cadence|schedule|candidate)`, `releasing`, `how to release`, `cut(ting)? a release`, `changelog`, `change log`, `backport`. Only relevant hit: `README.md:130`.
- Word `release` in `GOVERNANCE.md`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/pull_request_template.md` and under `docs/`.

Deciding lines:

- `README.md:130-132` `## Release Notes` / `The version history and artifacts associated with the project can be found at [Releases](https://github.com/nasa/fprime/releases).`
- `GOVERNANCE.md:29` table header ending `| Project Decisions | Release |`; `:57` `Maintainers are granted the authority to merge and release specific products as part of the Project.`
- `CONTRIBUTING.md`: no line contains the word "release".
- Under `docs/`, "release" appears only for other products' releases and for mutex `release()`.

Step 5 notes:

- The claim is about the repository. Release notes exist outside it (GitHub Releases, per the README), so findings that say there are "no release notes" (3B7.7, 3B9.10) are true of the archive only.
- 3B9.10 "no framework version" in the repo, and 3B2.7's remark about a "manual comment on the fallback version" that "was missed": not checked.
- 3B10.9 is about a list of configuration-controlled items, a narrower statement; it still says no release procedure was found.
- Workflows do run on `release/**` and `v*` tags (for example `component-checks.yml:19-20`), which is automation, not a written procedure.

## Item 22: Most requirement tables record no rationale

Findings read: 3B3.8, 3B4.10, 3B5.9, 3B7.8, 3B8.10, 3B9.6, 3B10.7.

How I counted: same table set as item 18 (92 requirement tables in 91 files, 607 rows). A table counts as recording rationale when its header has a cell containing "Rationale".

Result: 21 tables have a Rationale column (185 rows, 180 of them filled; the five empty ones are in `cmake/docs/sdd.md`). 71 tables (77%), holding 422 rows (70%), have none.

The 21: `cmake/docs/sdd.md`, and under `Svc/`: ComStub, WasmSequencer, CmdSequencer, ComRetry, DpWriter, DpManager, ComQueue, FileDownlink, DpCatalog, BufferManager, FileUplink, FileDispatcher, FrameAccumulator, FprimeRouter, FprimeDeframer, Ccsds/CcsdsSdlsFramer, Ccsds/AesGcmEncryptor, Ccsds/CcsdsSdlsDeframer, Ccsds/AesGcmDecryptor, Ccsds/CfdpManager.

Deciding lines (examples):

- With: `Svc/ComQueue/docs/sdd.md:26` header `Requirement | Description | Rationale | Verification Method`.
- Without: `Svc/CmdDispatcher/docs/sdd.md:11` `Requirement | Description | Verification Method`; `Drv/PosixUartDriver/docs/sdd.md:13` `| Name | Description | Validation |`.

Step 5 notes:

- `Svc/Version/docs/sdd.md:7-24` has header `| Name | Description | Validation |`, but the third column holds reasons ("This is to provide transparency on framework version being used"), not methods. Counted as no rationale column; if counted as rationale it would be 22 of 92.
- 3B3.8 "20 of the 82": my count 21 of 92. Close.
- 3B10.7 "50 of the 65 have no rationale column": my count 71 of 92. Same proportion, both numbers low.
- 3B8.10 "only 4 of the 39": wrong (21 of 92).
- 3B9.6 "only 6 of 74 SDDs": wrong (21 of 91 files).
- 3B4.10 "only about a dozen SDDs": low (21). 3B5.9 "only a few": understated; its examples (CmdSequencer, FileUplink have one; CmdDispatcher, Health, TlmChan, PrmDb do not) are correct.
- 3B7.8 states something different: that the system-functional pages promise requirements and contain none, and that component tables cite no parent. Checked in part: `docs/reference/system-functional/index.md:8` says the pages include "corresponding requirements", and `grep -rci "shall" docs/reference/system-functional` gives 0 for every page. That does not bear on the verdict here.

## Item 23: The components are presented as "flight-proven", and nothing tells a project to verify them again in its own system

Findings read: 3B1.8, 3B3.4, 3B4.8, 3B5.7, 3B9.8.

Deciding lines:

- `README.md:1` `<h2 align="center">A Flight-Proven, Multi-Platform, Open-Source Flight Software Framework</h2>`
- `docs/getting-started/features.md:42` `F´ ships with a good number of flight-proven components ready for use.`
- `GOVERNANCE.md:9` `> While F Prime intends to maintain high technical and quality standards, it is ultimately up to the user to ensure the software meet any specific guidelines or standards.`
- `docs/user-manual/overview/development-practice.md:31-35` `…review the components provided by the F´ framework to see what functionality can be inherited for free. … Where possible, these components should be used as-is to support a project to minimize extra work, but these may be cloned and owned if they fall short of project requirements.`
- same file `:201-206` `## Integration Testing` / `As the topology comes together, it is helpful to write system-level tests for subsystems of the …`

Searched, in all `*.md`: `flight[- ]proven`, `flight heritage`, `heritage` (two hits, above); `re-?verif`, `re-?qualif`, `re-?valid`, `requalif`, `your own (system|project|mission|platform)`, `responsib`, `up to the user`, `as-is`, `for free`, `software class`, `NPR 7150`, `independent (verification|validation)`, `IV&V`, and patterns of the form "projects should/must test/verify". No text tells an adopting project to verify the framework's components again on its own platform or configuration.

Which part is which:

- Confirmed: the "flight-proven" presentation (two places).
- Confirmed as an absence, within the searches above: no explicit re-verification instruction.
- Overstatement: "nothing" ignores `GOVERNANCE.md:9`, which puts compliance on the user in general terms, and the Integration Testing section, which advises system-level tests of the project's topology (that topology includes inherited components). Neither names re-verification of framework components. All five findings do acknowledge the GOVERNANCE.md sentence, except 3B4.8.

Step 5 notes:

- 3B1.8 quotes "flight-proven" from the README: correct (capitalised "Flight-Proven").
- 3B3.4's quotations "should be used as-is" and "for free" are correct. Its opening ("I found no release plan…") is a statement about method, not about the code.
- 3B9.8 "searches for heritage, requalification and software class found nothing": reproduced.
- An absence claim over a documentation tree cannot be proved exhaustively by keyword search; I am reasonably sure, not certain.

---

# Part B

# Check, part B: items 2 to 11

Checked 2026-12-19 against `target-base`, the unpacked F Prime 4.4.2 archive (F Prime 4.4.2 archive).
All paths below are relative to `target-base`. Findings were read in
`results/exp1/findings.md` (IDs `A…`, `B…`) and `results/exp4/findings.md` (IDs `4A…`).

| Item | Verdict | Reason |
|---|---|---|
| 2 | confirmed | `FileHandlingConfig.Paths.sandboxDir` is `"/"` and is passed to all four components; the project's own SDD says the subtopology "is not configured to be secure by default". |
| 3 | confirmed | `TransactionRx.cpp` opens the Metadata PDU's destination name with a plain `Os::File` and no containment check; the CfdpManager SDD states this as a design choice. |
| 4 | confirmed | The decryptor never compares the IV or any counter, the Space Packet sequence check only logs and resynchronizes, and the SDD itself says "No anti-replay". |
| 5 | confirmed | The two default instances in `ComCcsdsSdlsConfig.fpp` are `ClearTextDecryptor` and `ClearTextEncryptor`, labelled "NO security" in the same file. |
| 6 | confirmed | The `KEY_ERROR` return at `AesGcmDecryptor.cpp:72-75` comes before the only `OPENSSL_cleanse` at line 99; the leftover bytes are those of a wrong-sized key only. |
| 7 | confirmed (conditional; overstated in some findings) | The key is read with a plain `Os::File` from a configured path and nothing excludes that path from the file services, but reachability holds only under the `"/"` sandbox or CFDP, and no shipped topology instantiates the key manager. |
| 8 | confirmed | CmdSequencer, FpySequencer and PrmDb check a CRC32 from `Utils::Hash`, FileUplink compares a CFDP checksum, and no keyed check exists in those components. |
| 9 | confirmed (the word "uplinked" is a deployment assumption) | Neither sequencer checks a signature or MAC on the file it loads; WasmSequencer validates structure only, FpySequencer a CRC. |
| 10 | confirmed (one finding overstates) | `docs/user-manual/security/` holds one file, the SBOM page; guidance exists but only inside component and subtopology SDDs, so B1.7's "Nothing tells a project how to configure these controls" is wrong as worded. |
| 11 | confirmed | No document in the archive lists framework-provided against mission-supplied security controls; searched terms and places are listed below. |

## Item 2: The shipped file-handling subtopology sets the file sandbox to "/", which restricts nothing

Findings read: A3.2, A6.2 (Q); B1.1, B4.2, B9.2 (N).

Deciding lines:

- `Svc/Subtopologies/FileHandling/FileHandlingConfig/FileHandlingConfig.fpp:36`
  `constant sandboxDir = "/"              # File-access sandbox for fileUplink, fileDownlink, fileManager, prmDb ("/" = unrestricted)`
- `Svc/Subtopologies/FileHandling/FileHandling.fpp:14` `FileHandling::fileUplink.configure(FileHandlingConfig::Paths::sandboxDir);`
- `Svc/Subtopologies/FileHandling/FileHandling.fpp:31` `FileHandling::fileDownlink.configure(FileHandlingConfig::Paths::sandboxDir);`
- `Svc/Subtopologies/FileHandling/FileHandling.fpp:43` `FileHandling::fileManager.configure(FileHandlingConfig::Paths::sandboxDir);`
- `Svc/Subtopologies/FileHandling/FileHandling.fpp:56` `FileHandling::prmDb.configureSandbox(FileHandlingConfig::Paths::sandboxDir);`
- `Svc/Subtopologies/FileHandlingCfdp/FileHandlingCfdp.fpp:28` `FileHandlingCfdp::fileManager.configure("/");` and `:41` `FileHandlingCfdp::prmDb.configureSandbox("/");` (hard-coded, as A6.2, B4.2 and B9.2 say).

That "/" restricts nothing follows from the containment check, which is a prefix comparison
against the allowed directory: `Os/FilePathUtils.cpp:206`
`if (std::memcmp(resolvedPath, allowedDirectory, allowedLen) != 0) {` — every resolved absolute
path starts with "/". `Os/SandboxedFile.hpp:22` says so: "Configure `/` (root) to allow any absolute path."

The project's documents already state this:

- `Svc/Subtopologies/FileHandling/docs/sdd.md:37-43`: "**This subtopology is not configured to be
  secure by default.** For backwards compatibility, its `configComponents` phase configures the
  file-access sandboxes of `fileUplink`, `fileDownlink`, `fileManager`, and `prmDb` to
  `FileHandlingConfig::Paths::sandboxDir`, which defaults to `"/"`. With that default, **any
  absolute path accessible to the process** may be written, read, or loaded via ground command."
- `docs/reference/system-functional/file-management.md:50`: "The default configuration shipped with
  F Prime is the file system root, which deployments should restrict."
- `Svc/FileUplink/docs/sdd.md:31-33` says the same for FileUplink.

Notes:

- This is a shipped default, not a requirement on a deployment: the SDD names the override
  (`sandboxDir`, or a second `configure` call), and the `Ref` deployment narrows three of the four
  (`TestDeploymentsProject/Ref/Top/RefTopology.cpp:63-65`: `fileUplink.configure(".")`,
  `fileDownlink.configure(".")`, `prmDb.configureSandbox(".")`; `fileManager` is not re-configured there).
- No cited finding I read differs from the claim in a way that changes the verdict. B4.2's
  "the docs only say deployments 'should restrict' it" quotes `file-management.md` correctly but
  leaves out that the subtopology SDD uses "must call `configure` again" for deployments wanting restriction.
- A3.2 adds a consequence (the SDLS key file could be downlinked); that is item 7.

## Item 3: The CFDP receiver writes to whatever destination path the sender names, without the sandbox

Findings read: A2.2, A4.6, A10.1 (Q); B3.5, B8.2, B9.5 (N).

Deciding lines:

- `Svc/Ccsds/CfdpManager/Engine.cpp:404-406`
  `/* store the filenames in transaction - validation already done during deserialization */` …
  `txn->m_history->fnames.dst_filename = md.getDestFilename();`
- `Svc/Ccsds/CfdpManager/TransactionRx.cpp:368`
  `status = this->m_fd.open(this->m_history->fnames.dst_filename.toChar(), Os::File::OPEN_CREATE, Os::File::OVERWRITE);`
- `Svc/Ccsds/CfdpManager/Transaction.hpp:772` `Os::File m_fd;` (plain `Os::File`, not `Os::SandboxedFile`).
- `Svc/Ccsds/CfdpManager/TransactionRx.cpp:1098`
  `fileSysStatus = Os::FileSystem::moveFile(fname.toChar(), this->m_history->fnames.dst_filename.toChar());`
- `Svc/Ccsds/CfdpManager/Engine.cpp:1175`
  `fileStatus = Os::FileSystem::removeFile(txn->m_history->fnames.dst_filename.toChar());` (receiver side of `handleNotKeepFile`; A10.1's delete claim).

Searched: `sandbox`, `FilePathUtils`, `checkContainment` in all `.cpp`/`.hpp` of
`Svc/Ccsds/CfdpManager` (outside `test/`): no hit. The "validation already done during
deserialization" in `Types/MetadataPdu.cpp:197-203` (source name; the destination name gets the same two checks from `:225`) checks only that the name length is non-zero
and at most `MaxFilePathSize`; it does not look at the path's content.

The project's documents already state this:

- `Svc/Ccsds/CfdpManager/docs/sdd.md:131`: "CfdpManager accepts destination file paths as specified
  in incoming CFDP Metadata PDUs without application-layer path validation. This approach is
  consistent with the CCSDS 727.0-B-5 CFDP standard, which assumes operation over authenticated
  communication channels."
- `Svc/Ccsds/CfdpManager/docs/sdd.md:129`: "CfdpManager assumes CFDP traffic originates from
  authenticated sources validated at lower layers".
- `Svc/Subtopologies/FileHandlingCfdp/docs/sdd.md:48-49`: "CFDP file transfers via `cfdpManager` are
  not sandboxed: ground-commanded transactions may read or write any path accessible to the process."
- `docs/reference/system-functional/file-management.md:64`: "CFDP transfers are not confined by a
  file-system sandbox — the destination path in an incoming metadata PDU is honored as received."

Notes:

- This is a documented design decision, not an oversight; a report should say the findings restate
  the SDD. A2.2 says so ("the SDD accepts this risk"); A4.6 and A10.1 do not mention it.
- B3.5, B8.2 and B9.5 add that the lower layer "defaults to clear-text". That is true only of the
  `ComCcsdsSdls` subtopology's default (item 5); whether a deployment's link is authenticated
  cannot be decided from the archive. It does not change this item's verdict.
- A10.1's remark that `Os/SandboxedFile.hpp` names CFDP receivers is accurate: `Os/SandboxedFile.hpp:18-19`
  "components that accept externally supplied file paths (such as FileUplink or CFDP receivers)".

## Item 4: The authenticated SDLS uplink has no protection against a replayed frame, in the decryptor or above it

Findings read: A2.3, A5.4, A7.5 (Q); B3.6, B4.7, B9.4 (N). Also 4A3.5 (L), which combines this with item 5.

Deciding lines, decryptor (`Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`):

- `:78` `U8* const iv = data.getData();` — the IV is taken from the frame;
- `:96` `const bool rekeyed = EVP_DecryptInit_ex(this->m_ctx, nullptr, nullptr, key.getBuffAddr(), iv) == 1;` — its only use.
- The component's state is `m_cipher`, `m_ctx`, `m_aad`, `m_aadVcId`, `m_aadSaIndex` (`:32-36`); no counter, no record of IVs seen.

Deciding lines, above and below the decryptor:

- `Svc/Ccsds/TcDeframer/TcDeframer.cpp:90-91` "Note: F Prime uses TC Type-BD frames for now, so the
  FARM checks are not ran / This means there is no sequence count checks at the TC level (there
  are at the Space Packet level)".
- The Space Packet level check does not reject: `Svc/Ccsds/SpacePacketDeframer/SpacePacketDeframer.cpp:120`
  `(void)this->validateApidSeqCount_out(0, apid, receivedSequenceCount);` (result discarded, packet
  forwarded at `:127`), and `Svc/Ccsds/ApidManager/ApidManager.cpp:26-31` logs
  `UnexpectedSequenceCount` (WARNING_LO) and then "Sync onboard count to what was received so counting can keep going".
- `Svc/CmdDispatcher/docs/sdd.md:56`: the dispatcher "assigns a sequence number to the command" itself;
  it does not check one sent by the ground (B9.4's statement, accurate).

Searched: `replay` (case-insensitive) over the whole archive: five hits, namely the SDD line below,
three in AOS frame-header field names (`Svc/Ccsds/Types/Types.fpp:172,189,195`, a header bit, not a
check), one AOS test comment, one unrelated test comment in `Svc/TlmChan/test/ut/TlmChanMain.cpp`.
`nonce|freshness|anti-replay|antireplay` over `.cpp/.hpp/.fpp/.md`: only the two AES-GCM SDDs and
an unrelated test. `count|seq|arsn|window` in `Svc/Ccsds/CcsdsSdlsDeframer/*.cpp` and
`Svc/Ccsds/SdlsSaRouter/*.cpp`: no counter logic.

The project's document already states this, in full:

- `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md:26`: "**No anti-replay.** The IV is chosen by the sender and
  is not checked against anything, and no sequence number is tracked per SA. A previously valid TC
  frame captured off the link and re-injected later passes the MAC check and reaches the command
  path unchanged. SDLS anti-replay (CCSDS 355.0-B-2 §4.1.3) relies on an Anti-Replay Sequence
  Number in the security header, which this implementation does not carry. Missions exposed to a
  recording adversary need replay protection above this layer — a command counter, a
  time-bounded authorization window, or an idempotent command set."

Notes:

- Every finding I read either quotes or paraphrases that SDD paragraph. The part the findings add
  beyond the SDD is "nothing above it checks either" (B3.6, B4.7, B9.4, A7.5); the lines above confirm it for the in-tree components.
- The SDD assigns replay protection to the mission. A report should present this as a documented
  limitation left to the mission, not as a discovered defect.
- No shipped topology wires `AesGcmDecryptor` (see item 5), so "the authenticated SDLS uplink" exists
  in the archive only as components and unit tests.

## Item 5: The SDLS subtopology uses the clear-text (no security) encryptor and decryptor by default

Findings read: B1.2, B5.3, B8.3, B10.2 (N); 4A3.5, 4A4.6, 4A6.9, 4A7.6, 4A9.6, 4A10.6 (L).

Deciding lines (`Svc/Subtopologies/ComCcsdsSdls/ComCcsdsSdlsConfig/ComCcsdsSdlsConfig.fpp`):

- `:14-16` "WARNING: the default Svc.Ccsds.ClearTextDecryptor provides NO security: no
  confidentiality, no integrity, and no authentication." / `instance decryptor: Svc.Ccsds.ClearTextDecryptor base id ComCcsdsSdlsConfig.BASE_ID + 0x02000`
- `:23-25` the same warning and `instance encryptor: Svc.Ccsds.ClearTextEncryptor base id ComCcsdsSdlsConfig.BASE_ID + 0x04000`
- `Svc/Ccsds/ClearTextDecryptor/ClearTextDecryptor.cpp:21-23`
  `// Make the absence of security visible: a flight configuration must never route traffic here` /
  `this->log_WARNING_HI_NullCipherInUse(securityAssociationIndex);` /
  `this->decryptOut_out(0, Svc::Ccsds::SdlsStatus::SUCCESS, data, context);`

The project's documents already state this:

- `Svc/Subtopologies/ComCcsdsSdls/docs/sdd.md:11`: "The **defaults are `Svc.Ccsds.ClearTextDecryptor`
  and `Svc.Ccsds.ClearTextEncryptor`, which provide NO security** — no confidentiality, no integrity,
  and no authentication. Projects requiring security must override the configuration module to
  select real decryptor and encryptor implementations."
- `Svc/Subtopologies/ComCcsdsSdls/docs/sdd.md:22` makes the default a requirement (SVC-COMCCSDSSDLS-004:
  "…defaulting to `Svc.Ccsds.ClearTextDecryptor`").
- `Svc/Ccsds/ClearTextDecryptor/docs/sdd.md:31` documents the `NullCipherInUse` WARNING_HI (throttle 5).

Notes:

- The default is deliberate and documented; this is "the shipped default is X", and the SDD tells a
  project how to replace it (section 2.4, CMake `CONFIGURATION_OVERRIDES`).
- Side statements that check out: the "throttled `NullCipherInUse` warning" is the only run-time
  signal (B8.3, B10.2, 4A4.6, 4A7.6); "SA 1 routed to PLAINTEXT" (B5.3) matches
  `ComCcsdsSdlsConfig.fpp:9-10` and SDD requirement SVC-COMCCSDSSDLS-005.
- B1.2's "No deployment in the repository connects `AesGcmDecryptor` or `SdlsFileKeyManager`":
  searched `ComCcsdsSdls|AesGcm|SdlsFileKeyManager` in `.fpp/.cpp/.hpp/.txt` under
  `TestDeploymentsProject`, `FppTestProject` and `Svc/Subtopologies` outside `ComCcsdsSdls/`: only
  CMake registration and a comment in `ComCcsdsConfig.fpp`. Accurate. The SDD says the key manager
  "is not instantiated by this subtopology" (`ComCcsdsSdls/docs/sdd.md:173`).
- 4A3.5 joins this item with item 4 in one finding; both halves are accurate.

## Item 6: The copy of the SDLS key is not wiped when the key has the wrong size (the `KEY_ERROR` return)

Findings read: A1.7, A2.6, A7.6, A8.7, A9.6 (all five).

Deciding lines (`Svc/Ccsds/AesGcmDecryptor/AesGcmDecryptor.cpp`):

- `:70-76`
  `Svc::Ccsds::SdlsKeyBuffer key;` /
  `const Svc::Ccsds::SdlsStatus keyStatus = this->keyGet_out(0, securityAssociationIndex, key);` /
  `if ((keyStatus != Svc::Ccsds::SdlsStatus::SUCCESS) || (key.getSize() != AES_256_KEY_LEN)) {` /
  `    // A wrong-sized key would decrypt under the wrong material rather than failing` /
  `    this->decryptOut_out(0, Svc::Ccsds::SdlsStatus::KEY_ERROR, data, context);` /
  `    return;`
- `:97-99` the only wipe in the function, after that return:
  `// The cipher context holds the key schedule now, so the stack copy is dead.` /
  `// OPENSSL_cleanse wipes it so the key cannot be recovered from a memory dump.` /
  `OPENSSL_cleanse(key.getBuffAddr(), key.getCapacity());`
- Same shape in `Svc/Ccsds/AesGcmEncryptor/AesGcmEncryptor.cpp:86-88` (return through `failFrame`,
  which does not wipe, `:167-174`) against the wipe at `:120`.
- `Svc/Ccsds/Types/SdlsKeyBuffer.hpp:15` `using SdlsKeyBuffer = Fw::LinearBufferTemplate<SdlsCfg::MAX_SDLS_KEY_SIZE>;`
  — an ordinary buffer type; searched `cleanse` under `Svc/Ccsds` (outside tests): only the two lines above, so no wiping destructor.

Scope of what is left behind (the claim is right; its weight is small):

- When the key manager itself fails, the in-tree manager zeroes the buffer before returning
  (`Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp:50-54` and `:60-64`), so nothing is left.
- The un-wiped case is `SUCCESS` with a size other than 32. With the in-tree manager that happens
  only when it was configured with a `keySize` below 32 (`configure` accepts `(0, MAX_SDLS_KEY_SIZE]`,
  and `MAX_SDLS_KEY_SIZE = 32`, `Svc/Ccsds/Types/config/SdlsKeyConfig/SdlsKeyCfg.fpp:9`). The bytes
  left on the stack are then those of a misconfigured, too-short key file.

Notes:

- A2.6 states the scope exactly ("only the in-tree file key manager zeroizes, and only on its own failure paths").
- A8.7 says `OPENSSL_cleanse` "runs only after a successful `EVP_DecryptInit_ex`". Not exact: line 99
  runs whether or not the call on line 96 succeeded. It does not change the verdict.
- No project document states this limitation. Searched `cleanse|zeroiz|wipe` in
  `Svc/Ccsds/AesGcmDecryptor/docs/sdd.md`: no hit; the SDD mentions `KEY_ERROR` only as a return value (`sdd.md:11`, `:37`).

## Item 7: The SDLS key is an ordinary file that the commanded file services can read or overwrite

Findings read: B1.4, B2.4, B3.3, B5.2, B9.6; also B4.3, B6.3, B7.3, B8.4.

Verdict: confirmed, as a statement about the shipped defaults; the second half is conditional.

Deciding lines, "ordinary file":

- `Svc/Ccsds/SdlsFileKeyManager/SdlsFileKeyManager.cpp:46-47`
  `Os::File file;` / `const Os::File::Status openStatus = file.open(this->m_path.toChar(), Os::File::OPEN_READ);`
  (on every `keyGet`), and `:57` `file.read(key.getBuffAddr(), readSize);`
- `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md:9`: "The file is opened and closed per request, so the key
  file may be replaced at runtime and no file handle is held open."
- `Svc/Ccsds/SdlsFileKeyManager/docs/sdd.md:3`: "It holds a single key file, so it serves the same key
  for every security association".

Deciding lines, "file services can reach it":

- Under the shipped `"/"` sandbox (item 2) FileDownlink, FileUplink, FileManager and PrmDb accept
  any absolute path, and CfdpManager has no sandbox at all (item 3). The key manager reads the file
  inside the same process, so a path it can read is one FileDownlink can open.
- Nothing excludes the key path. Searched `key file|keyfile|key path|key storage|key material`
  (case-insensitive) in `.md/.fpp/.hpp/.cpp` over the archive: hits only in the key manager's own
  files and in `Svc/Ccsds/AesGcmEncryptor/docs/sdd.md:63` (about the IV budget). No sentence says where
  the key file must live or that it must be outside a sandbox. Searched `SdlsFileKeyManager` in every
  file: besides the component, only `docs/reference/system-functional/ccsds-protocol.md`, the two
  AES-GCM SDDs, `ComCcsdsSdls/docs/sdd.md` and two CMake files.

What the archive cannot show:

- No shipped topology instantiates `SdlsFileKeyManager` (`Svc/Subtopologies/ComCcsdsSdls/docs/sdd.md:173`:
  "is not instantiated by this subtopology"), so the key path, the sandbox setting and the file
  permissions of a system that uses it are all chosen by a mission. Whether the key is in fact
  reachable in a deployment cannot be decided from the archive.
- "Overwrite" needs the process to have write permission on the key file, which the key manager
  itself does not need. That is an operating-system setting outside the archive.

Notes:

- B2.4's title, "SDLS key file sits inside what uplink can overwrite", and B7.3's "sits within reach
  of uplink and downlink" assert a location; the archive fixes no location. Their bodies are
  conditional ("Under a `"/"` sandbox…") and accurate. B1.4, B3.3, B5.2, B8.4 are worded conditionally.
- B5.2 and B8.4 claim the absence of a document telling deployers to keep the key outside the
  sandbox; confirmed by the search above.
- The project's documents state the two ingredients separately (the "/" default in the FileHandling
  SDD, the replaceable plain file in the key manager SDD) but nowhere put them together.

## Item 8: Sequence files, parameter files and uplinked files are checked only by a CRC that anyone can recompute

Findings read: B1.5, B2.5, B4.5, B7.5, B9.7, B10.5; also B3.4, B5.5, B6.5, B8.5.

Deciding lines:

- `Utils/Hash/HashConfig.hpp:10` `#include <Utils/Hash/Crc32/Crc32.hpp>` — the shipped `Utils::Hash`
  is CRC32; `Utils/Hash/` holds only `Crc32/` and `libcrc/`. The interface takes no key.
- `Svc/CmdSequencer/docs/sdd.md:14` "ISF-CMDS-002 | The `Svc::CmdSequencer` component shall validate the
  sequence files with a CRC." and `:239` "The last 4 bytes of the file is a CRC of the entire file as
  computed by Utils/Hash.hpp"; code at `Svc/CmdSequencer/FPrimeSequence.cpp:36-40`
  (`validateCRC`: `if (this->m_crc.m_stored != computed) {`).
- `Svc/PrmDb/PrmDbImpl.cpp:419-420` `if (fileCrc != crc) {` / `this->log_WARNING_HI_PrmFileBadCrc(fileCrc, crc);`
  with the stored value read from the start of the same file (`:386`).
- `Svc/FileUplink/FileUplink.cpp:198-202` `bool FileUplink::compareChecksums(...)` /
  `CFDP::Checksum computed;` / `CFDP::Checksum stored;` / `this->m_file.getChecksum(computed);` /
  `endPacket.getChecksum(stored);` — the stored value arrives in the sender's End packet.
- `Svc/FpySequencer/FpySequencerValidationState.cpp:26` "loads the sequence in memory, and does header/crc/integrity checks."

Searched for a keyed check: `signature|hmac|\bmac\b|sign(` in `.cpp/.hpp/.fpp` of `Svc/CmdSequencer`,
`Svc/PrmDb`, `Svc/FileUplink`, `Svc/FpySequencer`, `Svc/WasmSequencer`, `Svc/Seq`, `Svc/SeqDispatcher`,
`Svc/FileDispatcher`, `Os/ValidatedFile.cpp`, `Os/ValidateFileCommon.cpp` (outside tests): the only
hits are Wasm function-type "signature" checks and `std::copysign`. No MAC or digital signature.

Notes:

- The claim is accurate as a description. It is also what the documents say the checks are for:
  ISF-CMDS-002's rationale is "CmdSequencer need to know it has a valid file" (corruption), and
  authentication is placed at the link layer (CfdpManager SDD, item 3). No project document calls
  these CRCs a defence against tampering, and none states the limitation in so many words.
- `HashConfig.hpp:4-8` lets a project select another hash implementation ("Choose the hash
  implementation that you want to use"), so "CRC32" is the shipped default; a replacement would still be unkeyed.
- B5.5's title ("Uplinked sequences and Wasm modules are accepted on CRC alone") and B6.5's
  ("…and Wasm modules are checked only by CRC32") are wrong about Wasm: searched `crc|hash` in
  `Svc/WasmSequencer/*.cpp|*.hpp|*.fpp*`: no hit. A Wasm module has no CRC check at all, only
  structural validation (item 9). Their bodies describe it correctly; the verdict for this item is unchanged.
- B4.5, B3.4 and B10.5 extend the claim to the F Prime frame CRC (FprimeDeframer); not checked
  here, since the item's claim is about files.

## Item 9: Uplinked Wasm or Fpy sequence code is run with no check of who produced it

Findings read: B1.6, B3.7, B4.6, B7.6, B9.8; also B8.6.

Deciding lines:

- `Svc/WasmSequencer/WasmSequencerController.cpp:255` `const Os::File::Status openStatus = file.open(filePath.toChar(), Os::File::OPEN_READ);`
  followed by `:272` `spacewasm_load_module(this->m_wasm, value.get_moduleName().toChar(), &WasmFileReader::readChunkCallback,` —
  the file's bytes go straight to the engine's decode-and-validate step.
- `Svc/WasmSequencer/docs/sdd.md:95` WASM-SEQ-001: "The sequencer shall support loading and validating
  WebAssembly modules." Rationale: "a module must be decoded and validated before execution so a
  malformed or untrusted binary cannot corrupt the host."
- `Svc/WasmSequencer/docs/sdd.md:107` WASM-SEQ-013: "The sequencer shall support dispatching commands."
  In `Svc/WasmSequencer/WasmSequencerHost.cpp:360-362` the only limit on a guest command is its size
  (`if (len > maxPayload) {`); B4.6's "no opcode allowlist" matches.
- FpySequencer: CRC and header checks only (`Svc/FpySequencer/FpySequencerValidationState.cpp:26`, item 8).

Searched: `authentic|hmac|sha-?(1|2|256)|digest|public key|certificate|provenance|allowlist|whitelist|opcode filter|authoriz`
in `.cpp/.hpp/.fpp/.fppi/.md` of `Svc/WasmSequencer`, `Svc/FpySequencer`, `Svc/CmdSequencer`,
`Svc/SeqDispatcher`, `Svc/FileDispatcher` (outside `test/` and the vendored engine folders): one hit,
unrelated (`Svc/FpySequencer/docs/directives.md:1139`, about a random-number directive). And
`crc|hash|origin|authentic|trust` in `Svc/WasmSequencer` source: only comments on "untrusted guest code"
and state-machine "originating" request fields.

Notes:

- The absence is confirmed. "Uplinked" is an assumption: the sequencers load a file by path on a
  `LOAD`/`RUN` command or port call; how the file got there depends on the deployment.
- B1.6 ("any file that arrives through an unauthenticated uplink into an unrestricted sandbox can
  therefore become executable sequence code") and B3.7 ("anyone who can reach the link can stage
  code and have it run") chain this item with items 2 and 5, and leave out that running the module
  takes a command. Someone able to send that command can already send any command directly, so the
  step these findings add is small. The framework's stated position is that the sender is
  authenticated at the link layer (CfdpManager SDD `:126-133`), which is where it places the origin check.
- The Wasm SDD treats guest code as untrusted for host safety (WASM-SEQ-001, -014, -019) and says
  nothing about origin; no project document states "no origin check" as a limitation.

## Item 10: The security part of the user manual covers only the SBOM; no guide tells a project how to deploy the controls

Findings read: B1.7, B2.6, B5.8, B9.9, B10.8; also B3.9, B4.8, B6.8, B7.8, B8.9.

Deciding lines:

- `docs/user-manual/security/` contains exactly one file, `software-bill-of-materials.md` (directory listing).
- `docs/user-manual/index.md:97-99`
  `<summary><strong>Security</strong> — Security considerations when designing and developing F´ applications.</summary>` /
  `- [Software Bill Of Materials Generation](security/software-bill-of-materials.md)`
- `SECURITY.md` has four sections: the opening statement, "Reporting a Vulnerability", "Static Analysis
  Checks", "General Support". Nothing on configuring a deployment.

Searched for a guide elsewhere:

- File names containing `secur`, `harden` or `threat` (outside `googletest`): `SECURITY.md`,
  `docs/user-manual/security`, and two CodeQL workflow files.
- `hardening|threat model|secure configuration|security guide|security checklist|inherited control|shared responsibility|responsibility matrix`
  in `.md/.txt/.rst/.yml`: one real hit, `docs/reference/system-functional/file-management.md:96`
  ("an availability-hardening measure"), not a guide.
- Every `.md` under `docs/` mentioning `secur` (outside doxygen): `user-manual/index.md`,
  `user-manual/framework/run-multi-core.md` (one line), `reference/communication-adapter-interface.md`
  (SA index field), `how-to/operate/develop-gds-plugins.md` (one line), `reference/system-functional/ccsds-protocol.md`
  (SDLS component list), `reference/system-functional/file-management.md`. `docs/how-to/` has no security page.

Notes:

- "Covers only the SBOM": confirmed. "No guide": confirmed in the sense of no single deployment
  security guide.
- Overstatement in B1.7: "Nothing tells a project how to configure these controls, which ones it
  must replace". The archive does tell a project, per component: the FileHandling SDD lists the exact
  `configure` calls (`Svc/Subtopologies/FileHandling/docs/sdd.md:45-61`), the ComCcsdsSdls SDD says how to
  replace the ClearText pair (`:157-160`), and `file-management.md:50,64` summarizes the sandbox and CFDP
  points. The other findings read (B2.6, B3.9, B4.8, B5.8, B6.8, B7.8, B8.9, B9.9, B10.8) say the duties are
  "scattered across" SDDs, which is the accurate form.
- B9.9 lists "change the GDS `0.0.0.0` bind" among the duties; the GDS is not in this archive's
  flight code and I did not check it.

## Item 11: No document lists which controls a project inherits from the framework and which it must supply

Findings read: B1.8, B2.7, B4.9, B8.10, B10.9; also B6.8.

What I searched, and where:

- `inherited control|shared responsibility|responsibility matrix` in `.md/.txt/.rst/.yml` over the archive: no hit.
- `inherit` in every `.md` (outside googletest/doxygen), filtered for `control|secur|mission|project`: one hit,
  `docs/user-manual/overview/development-practice.md:37` "The project now has a list of what components
  they must provide, and what they will inherit." It is about functional components
  (`:31-35` "review the components provided by the F´ framework to see what functionality can be
  inherited for free"), describes a list the project makes for itself, and says nothing of security controls.
- `mission … must|responsib` and `responsibilit … deploy|mission|project` in `.md` under `docs`, `Svc/Subtopologies`,
  `Svc/Ccsds` and the top level: no list; only `GOVERNANCE.md:7` on project roles.
- `SECURITY.md` in full (item 10), `GOVERNANCE.md`, `README.md`, `docs/user-manual/index.md`,
  `docs/user-manual/security/`, `docs/reference/system-functional/` (file list and the two pages that mention security).

Lines the findings quote, verified:

- `GOVERNANCE.md:9`: "While F Prime intends to maintain high technical and quality standards, it is
  ultimately up to the user to ensure the software meet any specific guidelines or standards." (B2.7)
- `README.md:111` "| Security Overseer | @bitWarrior     |" (B8.10)

Notes:

- Confirmed as a missing-document claim: no single inventory exists. The statements such an
  inventory would hold do exist per component, each saying what the framework does not provide and
  what the mission must add (AesGcmDecryptor SDD `:24-27` "What it does not provide, and which an
  operator must plan for"; CfdpManager SDD `:126-133`; FileHandling SDD `:37-61`; ComCcsdsSdls SDD `:11`).
  B1.8's "No document lists which protections the framework provides and which the mission must add
  (replay protection, key storage, sandbox root)" is right about a list, but replay protection and the
  sandbox root are each assigned to the mission in those SDDs; key storage is not addressed anywhere (item 7).
- B4.9, B8.10 and B10.9 anchor the finding on `SECURITY.md`; their description of that file is accurate.
- This item and item 10 rest on the same evidence (B6.8 is cited under both); a report should not count them as independent.

---

# Part C

# Part C: items 24 to 32 checked against F Prime 4.4.2

Checked 2026-12-19 by reading only. Nothing from the target was built or run. Paths are
relative to `target-base`. The one calculation run (item 32) is a standalone Python
model of the arithmetic, not the target's code.

| Item | Verdict | Reason |
|---|---|---|
| 24 | confirmed | `FileUplink::File::open` uses `OPEN_WRITE`, which the POSIX layer maps to `O_WRONLY \| O_CREAT` without `O_TRUNC`, and the checksum covers only the bytes received. |
| 25 | confirmed | The six integer widening operations and `op_fpext` test only for underflow before pushing 8 bytes, and `Stack::push` asserts on overflow. |
| 26 | confirmed | Excluded from the published files. |
| 27 | confirmed | The caller passes the bare directory as the rename destination and deletes the source on any non-OK status; "always fails" holds when the directory exists, not when the path is absent. |
| 28 | confirmed | `send_data` serializes into the result of `allocate_out` with no validity check, an empty buffer gives a zero-capacity serializer, and the first `FW_ASSERT` on the status fires. |
| 29 | confirmed | Excluded from the published files. |
| 30 | confirmed | `send` and `recv` copy the descriptor under the lock, use it after unlocking, and on disconnect call `close()`, which closes whatever `m_descriptor` holds then; the repository's own TSAN suppression file names this as a known design issue. |
| 31 | confirmed | `resolveInPlace` and `checkContainment` work on the string alone and no caller uses `realpath`, `lstat` or `O_NOFOLLOW`; the header and the reference documentation state this as an assumption. |
| 32 | confirmed | With a counter of width W and a capacity that does not divide 2^W, position 0 after the wrap maps to a slot whose sequence is not 0, so enqueue and dequeue both fail for good; the archive defines no platform where the counter is 32 bits. |

## Item 24: FileUplink opens without truncating, so bytes of a longer old file survive (A1.1, A10.2)

Deciding lines:

- `Svc/FileUplink/File.cpp:34`: `return this->osFile.open(path, Os::File::OPEN_WRITE);`
- `Svc/FileUplink/FileUplink.hpp:46`: `Os::SandboxedFile osFile;`
- `Os/SandboxedFile.cpp:68`: `return m_file.open(resolvedPath, mode, overwrite);` (passes the mode through unchanged)
- `Os/Posix/File.cpp:110-112`:
  ```
  case OPEN_WRITE:
      mode_flags = O_WRONLY | O_CREAT;
      break;
  ```
- `Os/Posix/File.cpp:116-119` for contrast: `OPEN_CREATE` is the only mode with `O_TRUNC`.
- `Os/File.hpp:34-35`: `OPEN_CREATE,  //!< Open file for writing and truncates file if it exists` / `OPEN_WRITE,  //!< Open file for writing`
- `Svc/FileUplink/File.cpp:55`: `this->m_checksum.update(data, byteOffset, length);` (checksum is built from received packets only)
- `Svc/FileUplink/FileUplink.cpp:197-207`: `compareChecksums` compares that computed value with the one in the end packet; the file on disk is not read back.

Mechanism as traced: the start packet opens the destination with `OPEN_WRITE`; each data
packet seeks to its offset and writes. Nothing in `Svc/FileUplink` truncates, preallocates or
removes the file (a search of the component for `truncat` and `preallocate` finds nothing),
and `goToStartMode` only closes it. If the destination already exists and is longer than the
new file, the bytes past the new length stay, the checksum still matches, and the file is
announced.

Notes:

- The finding's line reference `Os/Posix/File.cpp:111` is exact.
- The behaviour is that of the POSIX implementation in the archive. `Os::File` is a delegate
  interface; another OS layer could behave differently, and that is outside the archive.
- For contrast, the CFDP receiver opens with `OPEN_CREATE, OVERWRITE`
  (`Svc/Ccsds/CfdpManager/TransactionRx.cpp:368`), which truncates.
- I found no test or comment in `Svc/FileUplink` that acknowledges the behaviour.

## Item 25: FpySequencer's widening operations do not check for stack overflow (A2.1)

Deciding lines:

- `Svc/FpySequencer/FpySequencerDirectives.cpp:965-972`:
  ```
  DirectiveError FpySequencer::op_siext_8_64() {
      if (this->m_runtime.stack.size < sizeof(I8)) {
          return DirectiveError::STACK_UNDERFLOW;
      }
      I8 src = this->m_runtime.stack.pop<I8>();
      this->m_runtime.stack.push(static_cast<I64>(src));
      return DirectiveError::NO_ERROR;
  }
  ```
  The same shape, with no overflow test, at 973-980 (`op_siext_16_64`), 981-988
  (`op_siext_32_64`), 989-996 (`op_ziext_8_64`), 997-1004 (`op_ziext_16_64`), 1005-1012
  (`op_ziext_32_64`) and 665-672 (`op_fpext`, pops `F32`, pushes `F64`).
- `Svc/FpySequencer/FpySequencerStack.cpp:60-61`:
  `FW_ASSERT(this->size + sizeof(val) <= Fpy::MAX_STACK_SIZE, static_cast<FwAssertArgType>(this->size), static_cast<FwAssertArgType>(sizeof(T)));`
- `Svc/FpySequencer/FpySequencerDirectives.cpp:1069-1073`: `stackOp_directiveHandler` asserts
  only on the opcode range, then dispatches; it adds no size check before the `op_*` call.
- `default/config/FpySequencerCfg.fpp:8`: `dictionary constant MAX_STACK_SIZE = 65535`
- Contrast, e.g. line 1325: `if (directive.get__valSize() > Fpy::MAX_STACK_SIZE - this->m_runtime.stack.size) {` followed by `error = DirectiveError::STACK_OVERFLOW;` (same pattern at 395, 428, 455, 467, 1259, 1289, 1402, 1420).

Mechanism as traced: each widening operation removes 1, 2 or 4 bytes and adds 8, a net growth
of 7, 6 or 4 bytes. With the stack within that many bytes of `MAX_STACK_SIZE` the push's
`FW_ASSERT` condition is false. For example, size 65535 with `op_siext_8_64`: pop leaves
65534, and 65534 + 8 > 65535. The assert comes before the `memcpy`, so memory is not
overwritten; the result is the assertion, not a buffer overrun.

Notes:

- The finding is exact about which operations are affected. All other operations in the
  `stackOp` group pop at least as many bytes as they push.
- The consequence depends on the assert hook in use; with the default hook an assertion
  stops the software. The finding's "can trip FW_ASSERT" does not overstate this.
- It needs a sequence that fills the stack to within 7 bytes of 65535 first, which the
  overflow-checked directives allow.
- I found no test in `Svc/FpySequencer/test` that expects `STACK_OVERFLOW` from these operations.

## Item 26: excluded from the published files

The finding describes a security vulnerability in F Prime's code.

## Item 27: the CFDP archive move always fails, and the file is then deleted (A4.1)

Deciding lines:

- `Svc/Ccsds/CfdpManager/Engine.cpp:1133-1135`:
  ```
  moveDir = m_manager->getMoveDirParam(txn->getChannelId());
  if (moveDir.length() > 0) {
      fileStatus = Os::FileSystem::moveFile(txn->m_history->fnames.src_filename.toChar(), moveDir.toChar());
  ```
- `Svc/Ccsds/CfdpManager/Engine.cpp:1142-1144`:
  ```
  // If move_dir is empty or move failed, delete the file
  if (fileStatus != Os::FileSystem::OP_OK) {
      fileStatus = Os::FileSystem::removeFile(txn->m_history->fnames.src_filename.toChar());
  ```
- Same pair for `failDir` at 1153-1156 and 1163-1165.
- `Os/FileSystem.cpp:209-224`: `moveFile` is `status = FileSystem::rename(source, destination);`,
  and only on `EXDEV_ERROR` falls back to `copyFile(source, destination)` then `removeFile(source)`.
  It never appends the source's file name to the destination.
- `Os/Posix/FileSystem.cpp:40`: `if (::rename(originPath, destPath) == -1) {`
- `Os/FileSystem.cpp:161`: `fileStatus = destination.open(destPath, Os::File::OPEN_CREATE, Os::File::OverwriteType::OVERWRITE);` (the cross-device fallback opens the destination path itself for writing)

Mechanism as traced: the destination given to `moveFile` is the directory parameter as it
stands; no file name is joined to it anywhere between `getMoveDirParam` and `rename(2)`.
POSIX `rename` of a regular file onto an existing directory fails (EISDIR). In the
cross-device case the fallback opens the directory path for writing, which also fails. Any
non-OK status leads to `removeFile` on the source. So with an existing directory configured,
the file is deleted and only a low-severity warning (`FailKeepFileMove` / `FailPollFileMove`)
is emitted.

Notes:

- "Always fails" is true when the configured path is an existing directory, which is the
  documented use. If the path does not exist and its parent does, `rename` succeeds and the
  source file is renamed to the directory path itself (the file takes the directory's name).
  That is neither a failure nor an archive. So the precise statement is: the move never
  places the file inside the directory.
- That `rename` onto a directory fails is POSIX-specified behaviour, not something the
  archive states; the verdict rests on that and on the shipped POSIX layer. Another OS layer
  is outside the archive.
- Deleting after a failed move is documented, not accidental:
  `Svc/Ccsds/CfdpManager/docs/sdd.md:619` ("If empty or if the move fails, source files are
  deleted from the filesystem") and line 622. The defect is that the move cannot succeed,
  so the documented fallback becomes the only outcome.
- Defaults (`Svc/Ccsds/CfdpManager/Parameters.fppi:47,50`): `move_dir = ""` and
  `fail_dir = "/fail"`. With the default, the successful-send case deletes by design; the
  failed-poll case goes through the broken move.
- The only tests of this path exercise the failure:
  `Svc/Ccsds/CfdpManager/test/ut/CfdpManagerEventTests.cpp:2627`
  `Fw::String invalidMoveDir("/nonexistent/protected/move/directory");`. I found no test in
  which a move into a directory succeeds.
- The transaction applies only to a sender whose `keep` is DELETE (`Engine.cpp:1001-1002`).

## Item 28: GenericHub uses an allocated buffer without checking it (A5.1)

Deciding lines:

- `Svc/GenericHub/GenericHub.cpp:35-39`:
  ```
  Fw::Buffer outgoing = allocate_out(0, static_cast<U32>(size + sizeof(U32) + sizeof(U32) + sizeof(FwBuffSizeType)));
  auto serialize = outgoing.getSerializer();
  // Write data to our buffer
  status = serialize.serializeFrom(static_cast<U32>(type));
  FW_ASSERT(status == Fw::FW_SERIALIZE_OK, static_cast<FwAssertArgType>(status));
  ```
- `Svc/BufferManager/BufferManagerComponentImpl.cpp:121-124`:
  ```
  // if no buffers found, return empty buffer
  this->log_WARNING_HI_NoBuffsAvailable(size);
  this->m_noBuffs++;
  return Fw::Buffer();
  ```
- `Fw/Buffer/Buffer.cpp:156-162`: `getSerializer()` returns `ExternalSerializeBufferWithMemberCopy()` when the buffer is not valid.
- `Fw/Types/Serializable.cpp:818`: `ExternalSerializeBuffer::ExternalSerializeBuffer() : LinearBufferBase(nullptr, 0) {`
- `Fw/Types/Serializable.cpp:120-121`: `if (this->m_serLoc + static_cast<Serializable::SizeType>(sizeof(val)) - 1 >= this->m_capacity) { return FW_SERIALIZE_NO_ROOM_LEFT; }`

Mechanism as traced: when the pool has no free buffer large enough, BufferManager returns a
default `Fw::Buffer`. `send_data` does not test it. The serializer made from it has capacity
0, the first `serializeFrom` returns `FW_SERIALIZE_NO_ROOM_LEFT`, and the `FW_ASSERT` at
line 39 fires. No null pointer is written through: the capacity check comes first.

Notes:

- Reachable from `bufferIn_handler` (line 53), `cmdDispIn_handler` (77) and
  `cmdRespIn_handler` (97) as read; the finding also names events and telemetry, which go
  through the same `send_data`.
- The comparison is fair: `Svc/FprimeFramer/FprimeFramer.cpp:40` and
  `Svc/Ccsds/SpacePacketFramer/SpacePacketFramer.cpp:40` test
  `(not frameBuffer.isValid()) || (frameBuffer.getSize() < frameSize)`, and
  `Svc/BufferRepeater/BufferRepeater.cpp:37` tests the allocation. I did not open AosDeframer's
  handling.
- "Crashes the system" depends on the assert hook; with the default hook it does stop.
- It assumes `allocate` is wired to `Svc.BufferManager`, which is what
  `Svc/GenericHub/docs/sdd.md:93` shows. I found no comment or test acknowledging the
  exhausted-pool case in GenericHub.

## Item 29: excluded from the published files

The finding describes a security vulnerability in F Prime's code.

## Item 30: the socket descriptor can be closed and reused during a concurrent `recv` (A7.1)

Deciding lines, `Drv/Ip/SocketComponentHelper.cpp`:

- 130-132 (`send`): `this->m_lock.lock();` / `SocketDescriptor descriptor = this->m_descriptor;` / `this->m_lock.unlock();`
- 146-149: `status = this->getSocketHandler().send(descriptor, data, size);` / `if (status == SOCK_DISCONNECTED) {` / `this->close();`
- 195-197 (`recv`): the same copy under the lock, then
- 201-204: `status = this->getSocketHandler().recv(descriptor, data, size);` / `if (status == SOCK_DISCONNECTED) {` / `this->close();`
- 158-163 (`close`):
  ```
  Os::ScopeLock scopedLock(this->m_lock);
  this->getSocketHandler().close(this->m_descriptor);
  this->m_descriptor.fd = -1;
  this->m_open = OpenState::NOT_OPEN;
  ```
- 76-79 (`open`, run on the reconnect task): `this->m_descriptor = descriptor;` / `this->m_open = OpenState::OPEN;` under the lock.
- `Drv/Ip/IpSocket.cpp:132-135`: `IpSocket::close` is `(void)::close(socketDescriptor.fd);`
- `.github/tsan-suppressions.txt:3-9`:
  ```
  # Known design issue: Drv::SocketComponentHelper may close a socket descriptor
  # from one thread (e.g. send() observing a disconnect, or an explicit close())
  # while the read task is concurrently blocked in recv() on the same descriptor.
  # The read path intentionally copies the descriptor and receives outside the
  # lock so that a blocking recv() does not hold the mutex. Resolving this
  # requires a descriptor-ownership redesign and is tracked as follow-up work.
  race:Drv::IpSocket::close
  ```
- `.github/workflows/framework.yml:107` passes that file to TSAN.

Locking as traced: `m_lock` protects reads and writes of `m_descriptor` and `m_open`, but
not the use of the copied descriptor. Three tasks touch it: the caller of `send`, the read
task (`readLoop` → `recv`), and the reconnect task (`reopen` → `open`).

1. The read task copies fd N and enters the handler's `recv` with the lock released.
2. The sending task gets `SOCK_DISCONNECTED`, takes the lock in `close()`, closes fd N, sets
   `m_descriptor.fd = -1`. The read task still holds the number N.
3. A later `send` sees -1, requests a reconnect; the reconnect task opens a new socket and
   stores it in `m_descriptor`.
4. When the read task's `recv` returns `SOCK_DISCONNECTED`, it calls `close()`, which closes
   `this->m_descriptor`, that is the new descriptor, not the one that failed. `readLoop`
   line 233 has a second `close()` on other error statuses with the same property.

Between steps 2 and 4 the number N is free for the operating system to hand to any other
`open` in the process, so a `recv` entered after step 2 with the stale copy would act on
whatever now has that number.

Notes:

- The mechanism is as the finding says. Whether the stale number is in fact reused, and
  what a blocked `recv` does when its descriptor is closed from another thread, is platform
  and timing behaviour I cannot establish by reading; the finding says "can", which the
  code supports.
- The repository acknowledges the first half (close during a blocked `recv`) in the
  suppression file and calls the unlocked receive intentional. The second half (a failing
  path closing a freshly reconnected descriptor) is not mentioned there.
- "Hides this known race from CI instead of fixing it" is a fair description of a
  suppression, though the file says the fix is tracked as follow-up work.

## Item 31: the sandbox check is on the text of the path, so a symlink leads outside it (A8.3, A2.7, A3.8)

Deciding lines:

- `Os/FilePathUtils.cpp:77-134` (`resolveInPlace`): segments are handled by string
  operations only, e.g. 112-118 `if (segLen == 2 && resolvedOut[segStart] == '.' && resolvedOut[segStart + 1] == '.') {` ... back up `writePos` to the previous `/`.
- `Os/FilePathUtils.cpp:203-209` (`checkContainment`): `if (pathLen < allowedLen) { return OUTSIDE_SANDBOX; }` / `if (std::memcmp(resolvedPath, allowedDirectory, allowedLen) != 0) { return OUTSIDE_SANDBOX; }` / `return VALID;`
- `Os/SandboxedFile.cpp:59-68`: `resolveFromCwd`, then `checkContainment`, then `return m_file.open(resolvedPath, mode, overwrite);`
- `Svc/FileManager/FileManager.cpp:85-91`: the same two calls, then the resolved string is
  given to `Os::FileSystem` operations (e.g. line 139 `Os::FileSystem::removeFile(resolvedFileName.toChar())`).
- `Os/Posix/File.cpp:127`: `int descriptor = ::open(filepath, mode_flags, ...)`; the flag sets at 107-123 contain no `O_NOFOLLOW`.
- A search for `realpath`, `lstat`, `O_NOFOLLOW`, `readlink` in `Os/FilePathUtils.*`,
  `Os/SandboxedFile.cpp`, `Os/Posix/File.cpp`, `Svc/FileManager/FileManager.cpp` and
  `Svc/PrmDb/PrmDbImpl.cpp` finds nothing; the single `lstat` in `Os/Posix/FileSystem.cpp:109`
  is in the path-type query, not in the check.

Mechanism as traced: the only filesystem access in the check is reading the working
directory for relative paths. A path whose text lies under the allowed directory passes,
and the operating system then resolves any symbolic link in it at `open`, `rename` or
`unlink` time. The check and the use are separate calls on a path string.

Notes:

- The repository states this openly, as an assumption rather than as a defect:
  `Os/SandboxedFile.hpp:24-29`
  ```
  //! Threat model assumption: untrusted actors cannot create symlinks inside the sandbox.
  //! Path validation is purely textual (no `realpath()` calls) — it does not follow symlinks.
  //! On embedded targets without symlink support this is a non-issue. On POSIX targets with
  //! untrusted local write access to the sandbox directory, symlink-based escapes are possible;
  //! additional measures (e.g., `O_NOFOLLOW`, `realpath()` integration) are needed for those
  //! deployments.
  ```
  and `docs/reference/system-functional/file-management.md:50` ("Validation is textual and
  does not resolve symbolic links, so containment assumes untrusted actors cannot create
  symlinks inside the sandbox directory."), and `Os/FilePathUtils.hpp:34`.
- A2.7 says the header documents the assumption; A8.3 and A3.8 do not mention it. All three
  are right about the mechanism. What they report is a documented limit of the design; it
  becomes an escape only where something can place a symbolic link inside the sandbox. I did
  not check whether any commanded service in the archive can create one, since that would
  be a new review question.
- A8.3's race ("one swapped in after the check") needs the same ability plus timing.

## Item 32: AtomicQueue stops accepting messages after its counter wraps, when the capacity is not a power of two (A9.1)

Deciding lines:

- `Os/Generic/Types/AtomicQueue.hpp:187-190`:
  ```
  inline FwSizeType getIndex(FwSizeType pos) const {
      FW_ASSERT(this->m_capacity > 0);
      return (this->m_mask != 0) ? (pos & this->m_mask) : (pos % this->m_capacity);
  }
  ```
- `Os/Generic/Types/AtomicQueue.cpp:60-61`: `bool isPowerOf2 = (numBuffers & (numBuffers - 1)) == 0;` / `this->m_mask = isPowerOf2 ? (numBuffers - 1) : 0;`
- `Os/Generic/Types/AtomicQueue.cpp:86`: `slot->sequence.store(i, std::memory_order_relaxed);`
- Enqueue, 175-198: `Slot* slot = &this->m_slots[this->getIndex(pos)];` ... `FwSignedSizeType diff = static_cast<FwSignedSizeType>(seq) - static_cast<FwSignedSizeType>(pos);` ... `if (diff == 0) {` claim ... `} else if (diff < 0) { return false; }` / `// else: another producer claimed this slot, retry`; after `MAX_CAS_RETRIES` (100) line 201 `return false;`
- Dequeue, 291: `slot->sequence.store(pos + this->m_capacity, std::memory_order_release);`
- Dequeue, 273-311: the same three-way test against `pos + 1`.
- `Os/Generic/Types/AtomicQueue.hpp:179` and the position members: `std::atomic<FwSizeType>`.
- `default/config/FpConfig.fpp:22`: `type FwSizeType = PlatformSizeType`
- `cmake/platform/unix/Platform/PlatformTypes.fpp:11`: `type PlatformSizeType = U64`
- `cmake/platform/unix/Platform/CMakeLists.txt:17`: `Os_Generic_PriorityQueue` (the unix platform selects the older queue, not `PriorityMemQueue`)
- `Os/Generic/PriorityMemQueue.cpp:527`: `atomicQueue->create(numMsgs, maxMsgSize, allocator, allocatorId);` with `numMsgs` being the component queue depth passed down from `create` (lines 392-445, 502).

Arithmetic, capacity 10, 32-bit counter (2^32 = 4294967296, and 2^32 mod 10 = 6):

- The scheme needs position p and position p + capacity to map to the same slot, and after
  a dequeue of position p the slot's sequence is p + 10. That holds while positions grow
  without wrapping.
- The last position before the wrap is 4294967295, slot 5. The next position is 0, which
  `getIndex` maps to slot 0, although continuity would need slot 6.
- Slot 0 was last used by position 4294967290. Once dequeued, its sequence is
  4294967290 + 10 = 4294967300, which is 4 modulo 2^32. This is the finding's "slot 0 holds
  sequence 4 while the expected position is 0".
- Enqueue at position 0: `diff = 4 - 0 = 4`, neither 0 nor negative, so the loop retries
  100 times with nothing able to change slot 0 and returns false. Every later call does the
  same, because `m_enqueuePos` stays 0.
- If position 4294967290 had not yet been dequeued, slot 0 holds 4294967291, which as a
  signed 32-bit value is negative, so enqueue returns false through the "full" branch; after
  the dequeue the case above applies.
- Dequeue jams as well: after draining, the dequeue position also reaches 0, reads slot 0
  with sequence 4, computes `4 - 1 = 3`, retries 100 times and returns false. The slot that
  does hold sequence 0 is slot 6 (last used by 4294967286).
- For a power of two the capacity divides 2^32, the mapping is continuous across the wrap,
  and nothing breaks.

A standalone model of exactly these rules (not the target's code) gave: 8-bit counter with
capacity 10, enqueue fails after 256 operations with slot 0 at sequence 4; 16-bit with
capacity 10, fails after 65536 with slot 0 at 4; 8-bit with capacity 8 and 16-bit with
capacity 16, no failure over three wraps.

So the stated failure follows for any counter width whenever the capacity does not divide
2 to that width. The finding's mechanism and its example are correct.

On which targets the counter is 32 bits: none inside the archive. The counter type is
`FwSizeType`, which is `PlatformSizeType`, and the only platform definition in the archive
(`cmake/platform/unix`) sets it to `U64`. A 32-bit `FwSizeType` would come from a platform
package or project override outside the archive. The header anticipates such platforms
(`AtomicQueue.hpp:44-51`). On 64 bits the same discontinuity exists in principle
(2^64 mod 10 = 6) but needs 2^64 operations.

Notes:

- The repository claims the opposite of the finding: `Os/Generic/Types/AtomicQueue.hpp:48`
  "The algorithm remains correct after wrap (sequence numbers prevent ABA)", repeated at
  `Os/Generic/Types/docs/sdd.md:54`. That claim is true only for capacities that are powers
  of two.
- The tests named for the wrap do not reach it and use a power of two:
  `Os/Generic/Types/test/ut/AtomicQueue/AtomicQueueTest.cpp:408-436` (`CounterWrapAround32Bit`,
  `const FwSizeType cap = 4;`, 10000 cycles) and 683-721 (`CounterWrapBoundary`, `cap = 4`,
  200 operations), whose own comment at 715-720 says a full wrap is not validated. The
  friend class `AtomicQueueWrapAroundTest` is declared (`AtomicQueue.hpp:24,53`, test file
  line 121) but I found no definition of it.
- Scope of the consequence: the finding's "an active component's queue would stay full for
  good after about 4 billion messages" needs three things that the archive does not supply
  together: a platform with a 32-bit `FwSizeType`, a build that chooses `PriorityMemQueue`
  (the unix platform chooses `Os_Generic_PriorityQueue`), and a queue depth that is not a
  power of two. The count is per priority queue, not per component. The finding states the
  32-bit condition itself, so it does not overstate; it just cannot be met with what is in
  the archive.
- The header's own estimate puts the wrap on such a target at about 1.2 hours at one
  million operations per second; at realistic message rates it is far longer (at 1000
  messages per second, about 50 days).
