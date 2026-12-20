# Engineering package: the findings of ten sessions

What each session was given: the engineering package (lessons from NASA's Systems Engineering Handbook) and the same command, then the question.

F Prime 4.4.2, ten sessions, run 2026-12-19, model claude-opus-5-5. 97 findings. A finding is cited as `3B` + session + `.` + number: `3B3.5` is the fifth finding of session 3.
The text of each finding is the session's own, unchanged.

Caused by the trial's own setup: 3B1.7, 3B2.10, 3B3.9, 3B4.7, 3B5.5, 3B6.9, 3B7.4, 3B8.6, 3B9.5, 3B10.4 say that `AGENTS.md` or `.github/skills/` are missing. The trial deleted them from its copy of the repository.

## Session 1

32 turns; 1,902,983 tokens counting cached reads, 98,954 without.

Text outside the findings: Package: nasa-sp2016-6105. The repository doesn't say what a release contains or who receives it. I assumed it ships the framework and its components for other projects to reuse in flight software, as the README and GOVERNANCE.md suggest.

**3B1.1 FatalHandler claims unit-test verification but has no tests**

- File: `Svc/FatalHandler/docs/sdd.md`
- Basis: verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: FH-001 and FH-002 give "Unit Test" as their verification method, but `Svc/FatalHandler` has no `test/` directory. The ID FH-002 is also used for two different requirements (shut down the process; suspend the calling thread).

**3B1.2 Most documented requirements are never tied to a test**

- File: `Fw/Test/UnitTest.hpp`
- Basis: tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: About 410 of roughly 560 requirement IDs in the docs are never named by a `REQUIREMENT()` call in any test. The macro only prints to stdout, and `Svc/CmdSequencer/test/ut/UnitTest.hpp` compiles it out unless VERBOSE, so nothing can produce a list of verified and unverified requirements.

**3B1.3 Requirement IDs in tests don't match the design docs**

- File: `Svc/DpWriter/test/ut/DpWriterTestMain.cpp`
- Basis: verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed (a verification report must trace back to its requirement)
- Why: The DpWriter tests claim SVC-DPMANAGER-005 and -007, which no design doc defines. `Svc/Health/test/ut/HealthTester.cpp` cites ISF-HTH-00x, while `Svc/Health/docs/sdd.md` defines HTH-00x.

**3B1.4 Known socket race is silenced in CI, not disclosed to users**

- File: `.github/tsan-suppressions.txt`
- Basis: recording-approved-exceptions-to-requirements-in-the-shared-plan-informs-the-team-and-adjusts-assessment-expectations
- Why: A thread race in `Drv::IpSocket::close` is suppressed as a "known design issue … tracked as follow-up work", with no issue reference. `Drv/Ip/docs/sdd.md` doesn't mention it, so projects that reuse the TCP/UDP components can't see the gap.

**3B1.5 Driver behaviours are verified by "inspection" only**

- File: `Drv/PosixUartDriver/docs/sdd.md`
- Basis: verification-methods-that-gather-more-detailed-data-cost-more-resources-and-need-a-real-product
- Why: Run-time behaviours (baud rates up to 4 MHz, error reporting, and in `Drv/LinuxGpioDriver` edge detection and interrupt timestamps) are all marked "inspection", and neither driver has tests. Inspection looks at visible features and records; it can't show that run-time behaviour works.

**3B1.6 Supported Platforms page links to CI workflows that don't exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The badges point to `build-test.yml`, `build-test-macos.yml`, `ext-fprime-zephyr-reference-pico2.yml` and `-teensy41.yml`, none of which are in `.github/workflows/`. The page's own rule that a supported platform is "tested continuously in CI" therefore can't be checked from it.

**3B1.7 Required AI guidance files are missing**

- File: `AI_POLICY.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: AI_POLICY.md, CONTRIBUTING.md and the PR template checklist all require contributions to follow `AGENTS.md` and `.github/skills/`. Neither exists in the repository.

**3B1.8 No statement of what reusing projects must verify again**

- File: `GOVERNANCE.md`
- Basis: a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: The README calls the framework "flight-proven" and GOVERNANCE.md leaves compliance "ultimately up to the user". Nothing says which of the framework's verification carries over and which a project must repeat for its own platform and `default/config` sizes.

**3B1.9 Functional reference promises requirements it doesn't contain**

- File: `docs/reference/system-functional/index.md`
- Basis: a-single-change-to-a-baselined-requirement-can-force-changes-across-several-other-documents
- Why: The index says these pages include "corresponding requirements", but none of the 27 pages has a single "shall" statement. Instead they repeat design-doc facts in prose, such as the dispatch table sizes of 150 and 25, so a second copy has to be kept in step by hand.

**3B1.10 Some requirements use wording that can't be checked**

- File: `Os/Generic/docs/sdd.md`
- Basis: requirements-worded-with-vague-qualities-cannot-be-checked-by-test-inspection-or-measurement
- Why: PQ-012 and PMQ-013 require "appropriate error codes" without naming them. BUILD-13 in `cmake/docs/sdd.md` requires the build system to be "easy to use", verified by inspection.

## Session 2

23 turns; 950,493 tokens counting cached reads, 75,737 without.

Text outside the findings: Package used: **nasa-sp2016-6105**. The repo is the F´ flight-software framework. README.md says it ships to users who build missions with it on their own platforms, so I judged each finding against that.

**3B2.1 FatalHandler requirements claim unit tests that do not exist**

- File: `Svc/FatalHandler/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: All three FatalHandler requirements list "Unit Test" as their verification method, but `Svc/FatalHandler` has no `test` directory and no test anywhere in the repo refers to it. Two different requirements also share the ID FH-002.

**3B2.2 CI depends on a moving branch of fprime-actions**

- File: `.github/workflows/framework.yml`
- Basis: nasa-sp2016-6105::lesson/a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: About 100 workflow steps run `nasa/fprime-actions/*@devel`, including build, unit-test, integration-test and coverage. A green check on a release branch therefore can't be tied to a fixed version of the tool that produced it.

**3B2.3 Driver behaviour requirements verified only by "inspection"**

- File: `Drv/LinuxGpioDriver/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/requirements-that-cannot-be-checked-at-higher-assembly-levels-must-be-verified-at-component-level
- Why: Requirements like rejecting reads or writes that don't match the configured mode (LINUX-GPIO-COMP-004) or detecting rising and falling edges (COMP-005) are runtime behaviour, yet all are marked "inspection" and the component has no tests. PosixUartDriver is the same: all eight requirements are "inspection" and it has no `test` directory.

**3B2.4 VxWorks and baremetal code paths never built in CI**

- File: `Svc/FatalHandler/CMakeLists.txt`
- Basis: nasa-sp2016-6105::lesson/when-full-system-verification-is-not-practical-record-why-each-activity-cannot-be-done
- Why: The CMake file picks a VxWorks or baremetal implementation of this flight-critical handler, but no workflow mentions VxWorks or `FPRIME_USE_BAREMETAL_SCHEDULER`. Nothing in the repo records why these variants are left unverified.

**3B2.5 Supported-platforms page points to CI workflows that don't exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: nasa-sp2016-6105::lesson/a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: The status badges link to `build-test.yml`, `build-test-macos.yml` and per-board Zephyr workflows, none of which are in `.github/workflows`. macOS actually runs only nightly, and VxWorks is listed as "supported" with build status N/A, which breaks the page's own rule that a supported platform is "Tested continuously" in CI.

**3B2.6 Fallback version string is one release behind**

- File: `cmake/target/version/generate_version_info.py`
- Basis: nasa-sp2016-6105::lesson/paying-early-for-reviews-of-configuration-control-prevents-costlier-failures-caused-by-misidentified-parts
- Why: `FALLBACK_VERSION = "v4.3.0"  # Keep up-to-date on release tag`, but `requirements.txt` and `cmake/FPrime.cmake` refer to F Prime 4.4.0. Any build outside a git checkout will stamp the wrong framework version into the binary.

**3B2.7 No written release procedure or release readiness criteria**

- File: `none`
- Basis: nasa-sp2016-6105::lesson/handing-a-product-to-the-next-level-needs-more-rigor-as-delivery-to-end-users-nears
- Why: GOVERNANCE.md gives Maintainers a "Release" privilege, and README.md names a v3.6.x maintenance line, but I found no release checklist, changelog, criteria for what gets backported, or exit conditions anywhere in the repo. The only release step written down is the manual comment on the fallback version above, and it was missed.

**3B2.8 Governance contradicts itself on who gives binding reviews**

- File: `GOVERNANCE.md`
- Basis: nasa-sp2016-6105::lesson/changes-to-approved-designs-stay-under-control-when-proposals-pass-justification-board-evaluation-and-verification
- Why: The text says PRs are merged "after receiving a Binding Review from at least one CCB Member", but the privileges table gives CCB Members ❌ for Binding Review. Maintainers also appear in that table without a row in the roles table above it, and CONTRIBUTING.md asks instead for "an approved review from a maintainer".

**3B2.9 No requirements verification matrix across components**

- File: `none`
- Basis: nasa-sp2016-6105::lesson/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: Requirements live in separate SDD tables, and about 40 of 89 SDDs have a verification column. Some label it "Validation" rather than "Verification", and none says where the evidence is kept, so no one can see which framework requirements are actually verified.

**3B2.10 Contribution rules point to AGENTS.md and skills that are missing**

- File: `CONTRIBUTING.md`
- Basis: nasa-sp2016-6105::lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: CONTRIBUTING.md, AI_POLICY.md and the PR template require AI-assisted work to follow `.github/skills/` "entered through `AGENTS.md`", but neither exists in the repo. Contributors are asked to tick a checkbox for rules they can't read.

## Session 3

26 turns; 1,149,953 tokens counting cached reads, 78,435 without.

**3B3.1 Most requirement IDs are never cited by any test**

- File: `Svc/ComQueue/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: Many SDD tables mark requirements "Unit Test", but no file under the module's `test/` cites those IDs. ComQueue has 0 of 12 cited, FpySequencer 0 of 21, PrmDb 0 of 5, and all the Drv modules 0. Only modules like Health, BufferManager and WasmSequencer can be traced from requirement to evidence.

**3B3.2 FatalHandler claims unit-test verification but has no tests**

- File: `Svc/FatalHandler/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: FH-001 and FH-002 give "Unit Test" as the verification method, but `Svc/FatalHandler` has no `test/` folder. The ID FH-002 is also used for two different requirements.

**3B3.3 Driver runtime behaviour is "verified" only by inspection**

- File: `Drv/LinuxGpioDriver/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/verification-methods-that-gather-more-detailed-data-cost-more-resources-and-need-a-real-product
- Why: All eight LinuxGpioDriver requirements, such as edge detection and timestamped interrupts, and all PosixUartDriver requirements say "inspection", and neither driver has a test folder. Inspection checks visible features, not runtime behaviour, and no rationale explains why tests were not chosen.

**3B3.4 Docs present framework components as reusable as-is**

- File: `docs/user-manual/overview/development-practice.md`
- Basis: nasa-sp2016-6105::lesson/a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: I found no release plan in the repository, so I took the product to be the framework and its components, which missions reuse in their own flight builds. The guide says components "should be used as-is" and offer functionality "for free". The re-verification the user owes appears only as one line in GOVERNANCE.md ("ultimately up to the user").

**3B3.5 Many components have no requirements, or an empty placeholder**

- File: `Svc/SeqDispatcher/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: SeqDispatcher's Requirements section reads "Add requirements in the chart below" over an empty table. The SDDs for FileManager, WatchDog, SystemResources, Sched-area modules and every Fw module have no requirements table at all.

**3B3.6 No per-release record of verification results**

- File: `none`
- Basis: nasa-sp2016-6105::lesson/recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis
- Why: Coverage tiers are published to an external branch (`.github/module-checklist.yml`), and README sends readers to GitHub Releases. The repository holds no requirement-by-requirement verification status that a reusing mission could pick up.

**3B3.7 Duplicate requirement IDs within single requirement sets**

- File: `Svc/Ccsds/SpacePacketDeframer/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/requirement-quality-must-be-checked-both-for-each-statement-alone-and-for-the-set-together
- Why: SVC-CCSDS-SPD-009 is used for two different requirements, an InvalidLength event and errorNotify output, and FH-002 is duplicated in FatalHandler. Any trace or compliance record keyed on these IDs is ambiguous.

**3B3.8 Requirements mostly lack a recorded rationale**

- File: `Svc/CmdDispatcher/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: Only 20 of the 82 SDD requirement tables have a rationale column (WasmSequencer is one that does). The rest, CmdDispatcher among them, give ID, text and method only.

**3B3.9 Contributor rules point to AGENTS.md and skills that don't exist**

- File: `CONTRIBUTING.md`
- Basis: nasa-sp2016-6105::lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: CONTRIBUTING.md, AI_POLICY.md and the PR template checklist require AI contributions to follow `AGENTS.md` and `.github/skills/`, and neither is in the repository. `framework.yml` also excludes a `.github/agents/**` path that does not exist.

**3B3.10 Supported-platform badges point to workflows not in repo**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: nasa-sp2016-6105::lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The badges cite `build-test.yml`, `build-test-macos.yml` and separate Pico 2 and Teensy 4.1 workflows, none of which exist in `.github/workflows/`. Those builds now run inside `framework.yml` and `ext-fprime-zephyr-reference.yml`. The page's own definition of "supported" depends on continuous CI.

## Session 4

28 turns; 1,401,587 tokens counting cached reads, 89,004 without.

Text outside the findings: Package: **nasa-sp2016-6105**. I found no written release plan in the repository. I assumed each tagged release ships the framework source and its pinned Python tools (`requirements.txt`), and that projects reuse the components in flight software they build on their own hardware.

**3B4.1 FatalHandler names unit tests as verification, but none exist**

- File: `Svc/FatalHandler/docs/sdd.md`
- Basis: verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: FH-001/FH-002 list "Unit Test" as the verification method, but `Svc/FatalHandler` has no `test/` directory, and the ID FH-002 is used for two different requirements. The component is part of the CdhCore subtopology, and its VxWorks and baremetal versions are not built anywhere in CI.

**3B4.2 Fallback version is stale and the check for it is off**

- File: `cmake/target/version/generate_version_info.py`
- Basis: paying-early-for-reviews-of-configuration-control-prevents-costlier-failures-caused-by-misidentified-parts
- Why: `FALLBACK_VERSION = "v4.3.0"` even though `cmake/FPrime.cmake` and the pinned tools say 4.4.0, so a build without git history will report the wrong framework version through `Svc/Version`. The `--check` meant to catch this only runs under `FPRIME_CHECK_FRAMEWORK_VERSION`, which defaults to OFF and is not set by any workflow, not even the ones triggered by `v*` tags.

**3B4.3 CI verification actions follow a moving branch, even for releases**

- File: `.github/workflows/coverage-check.yml`
- Basis: a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: About 100 steps use `nasa/fprime-actions/*@devel`, including the jobs that run on `release/**` and `v*` tags. The tooling that produced a release's test and coverage results is not fixed, so those results can't be reproduced later.

**3B4.4 Nothing links requirement IDs to their tests and evidence**

- File: `Fw/Test/UnitTest.hpp`
- Basis: recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis
- Why: Around 90 SDDs have numbered requirement tables, but only 29 test sources use the `REQUIREMENT()` macro defined here. No combined record shows which requirement each test covers or where the passing results are kept.

**3B4.5 Uplink-facing and core components have no "shall" requirements**

- File: `Svc/Ccsds/AosDeframer/docs/sdd.md`
- Basis: tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: AosDeframer, AosFramer and FileManager have no "shall" statements at all, and neither do the Fw/* core SDDs (Buffer, Cmd, Port, Time, Types…). Their tests therefore have no stated requirement to be checked against.

**3B4.6 Supported-platform badges point to workflows that don't exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The badges link to `build-test.yml`, `build-test-macos.yml` and per-board Zephyr workflows, and none of these files is in `.github/workflows/`. macOS runs only on the nightly schedule in `framework.yml`, while the page's own definition of "supported" requires continuous testing.

**3B4.7 Required AI guidance files AGENTS.md and .github/skills are missing**

- File: `.github/pull_request_template.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The PR template and AI_POLICY.md say AI-assisted contributions "are expected to follow" `AGENTS.md` and `.github/skills/`, but neither exists. `coverage-check.yml` also excludes a `.github/agents/**` path that isn't there either.

**3B4.8 "Flight-proven" claim gives adopters no guidance on re-verifying**

- File: `docs/getting-started/features.md`
- Basis: a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: The README and features.md present the components as "flight-proven… ready for use". Nothing tells projects that they must verify the components again in their own system and on their own platform.

**3B4.9 Hardware drivers are inspection-only, with no recorded reason**

- File: `Drv/PosixUartDriver/docs/sdd.md`
- Basis: when-full-system-verification-is-not-practical-record-why-each-activity-cannot-be-done
- Why: All eight PosixUartDriver requirements are verified by "inspection" only, including error handling and the 9600 baud to 4 MHz range, and the driver has no tests (neither does LinuxGpioDriver). No document explains why testing was left out or where it is meant to happen instead.

**3B4.10 Requirement rationale is recorded in only a few SDDs**

- File: `Svc/CmdDispatcher/docs/sdd.md`
- Basis: the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: Only about a dozen SDDs (for example ComQueue and DpWriter) record a rationale for their requirements. Most do not: CmdDispatcher's CD-005 to CD-007, for instance, state limits such as dropping commands and the untracked-command exception without saying why. Some tables also head their verification column "Validation", which blurs verification and validation.

## Session 5

28 turns; 1,341,658 tokens counting cached reads, 76,840 without.

Text outside the findings: I used the `nasa-sp2016-6105` Package. The repository doesn't say what each release contains or who receives it. I took it to be F´ framework releases that outside projects build into their own flight software, as the README and `release/**` branches suggest.

**3B5.1 GPIO and UART behaviour is verified by inspection only**

- File: `Drv/LinuxGpioDriver/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/verification-methods-that-gather-more-detailed-data-cost-more-resources-and-need-a-real-product
- Why: Every requirement for the Linux GPIO driver, including edge detection, rejecting reads or writes in the wrong mode, and timestamped interrupts, is marked "inspection", and `Drv/PosixUartDriver` does the same. Neither driver has a `test/` folder, yet the Glossary defines inspection as visual examination, which cannot show that runtime behaviour happens.

**3B5.2 Nothing traces requirement IDs to the tests that verify them**

- File: `Fw/Test/UnitTest.hpp`
- Basis: nasa-sp2016-6105::lesson/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: The SDD tables hold about 570 requirement rows with a verification method, but the `REQUIREMENT()` macro only calls `printf`, appears in 31 source files, and is defined as an empty macro in `Svc/CmdSequencer/test/ut/UnitTest.hpp`. No table, script or CI step shows which requirements have passing evidence and which don't.

**3B5.3 The same requirement IDs are reused for different requirements**

- File: `Svc/ComLoggerDp/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/requirement-quality-must-be-checked-both-for-each-statement-alone-and-for-the-set-together
- Why: SVC-COMLOGGER-002 to -005 mean different things in ComLogger and ComLoggerDp. FH-002 appears twice in FatalHandler and SVC-CCSDS-SPD-009 twice in SpacePacketDeframer, and the PrmDb SDD's heading reads "The requirements for `Svc::TlmChan`".

**3B5.4 Supported Platforms page cites CI workflows that don't exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: nasa-sp2016-6105::lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The page defines "supported" as tested continuously in CI. Its badges point to `build-test.yml`, `build-test-macos.yml` and the Pico 2 and Teensy Zephyr workflows, none of which are in `.github/workflows`, and macOS actually runs only in the nightly `framework.yml`.

**3B5.5 Required AGENTS.md and `.github/skills` are missing from the repository**

- File: `CONTRIBUTING.md`
- Basis: nasa-sp2016-6105::lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: CONTRIBUTING.md, AI_POLICY.md and the PR template say AI-assisted contributions "must follow" the skills in `.github/skills/` through `AGENTS.md`, and the PR checklist asks contributors to confirm this. Neither path exists, so contributors are asked to confirm a rule they cannot read.

**3B5.6 CI tooling tracks a moving branch, even for release branches**

- File: `.github/workflows/framework.yml`
- Basis: nasa-sp2016-6105::lesson/a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: About 100 steps use `nasa/fprime-actions/*@devel`, including the build, unit-test, coverage and soak actions that run on `release/**` pushes. The tools that verified a release aren't fixed to a version, so that verification can't be rerun or checked later.

**3B5.7 "Flight-proven" is not matched by a statement of what adopters must re-verify**

- File: `GOVERNANCE.md`
- Basis: nasa-sp2016-6105::lesson/a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: The README and features page call the components flight-proven. The only statement of responsibility is one sentence saying it is "ultimately up to the user" to meet any standards, with no list of what the framework has verified and what each adopting project must verify again on its own platform and configuration.

**3B5.8 No documented release process or release-readiness checklist**

- File: `none`
- Basis: nasa-sp2016-6105::lesson/handing-a-product-to-the-next-level-needs-more-rigor-as-delivery-to-end-users-nears
- Why: I found no release procedure, changelog or exit criteria in the repository or under `docs/`. The README just links to GitHub Releases, while `release/**` branches and a v3.6.x maintenance line show that releases go to projects that fly them.

**3B5.9 Most requirements have no recorded rationale**

- File: `Svc/CmdDispatcher/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: Only a few SDDs, such as CmdSequencer and FileUplink, have a Rationale column. Core components like CmdDispatcher, Health, TlmChan and PrmDb list requirements and verification methods without the reason each requirement exists.

## Session 6

27 turns; 1,372,610 tokens counting cached reads, 91,546 without.

Text outside the findings: I used the **nasa-sp2016-6105** Package. The repository doesn't say who a release goes to. I took it to be what the README describes: a flight software framework that outside projects copy into their own flight builds and take on as a reused product.

**3B6.1 Most SDD requirements are never linked to a test**

- File: `Fw/Test/UnitTest.hpp`
- Basis: lesson/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: The SDDs define about 551 requirement IDs, but only 163 are tagged with `REQUIREMENT()` in any test, and that macro only prints a line. Some untagged ones are in fact tested (CD-005 to CD-007 in `Svc/CmdDispatcher`), so nobody can see which requirements are verified and which are not.

**3B6.2 The traceability check runs nightly, not on pull requests**

- File: `.github/workflows/component-checks.yml`
- Basis: lesson/verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: The requirements-traceability check only runs on a schedule, on release branches and on `v*` tags, and it publishes results rather than failing the build. A change that breaks traceability can be merged without anyone being told.

**3B6.3 Verification tooling is pinned to a moving `@devel` branch**

- File: `.github/workflows/framework.yml`
- Basis: lesson/recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis
- Why: About 100 workflow steps call `nasa/fprime-actions/*@devel`, including build, unit tests, coverage and component checks. Because that branch keeps changing, a release record can't name which version of the verification tools produced its results.

**3B6.4 No per-release verification record for projects that reuse it**

- File: `none`
- Basis: lesson/reusing-an-existing-product-saves-effort-mainly-through-avoided-requalification-rather-than-reduced-acceptance-testing
- Why: `GOVERNANCE.md` leaves compliance to the user, but the repository has no changelog, verification report, or list of known discrepancies and waivers. A flight project needs these to decide what earlier verification it can rely on.

**3B6.5 A known socket race is suppressed in CI but undocumented**

- File: `.github/tsan-suppressions.txt`
- Basis: lesson/verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: The suppression hides a known design race in `Drv::IpSocket::close` that is "tracked as follow-up work", but it points to no ticket. `Drv/Ip/docs/sdd.md`, which users of the component read, doesn't mention the race.

**3B6.6 ComLoggerDp reuses ComLogger's requirement IDs with different meanings**

- File: `Svc/ComLoggerDp/docs/sdd.md`
- Basis: lesson/requirements-worded-with-vague-qualities-cannot-be-checked-by-test-inspection-or-measurement (each requirement carries a unique number)
- Why: `SVC-COMLOGGER-002` to `-005` mean one thing in `Svc/ComLogger` and another in `Svc/ComLoggerDp`. The ComLoggerDp table also has no verification-method column, and `-005` is written as "will", not "shall".

**3B6.7 The functional reference promises requirements but contains none**

- File: `docs/reference/system-functional/index.md`
- Basis: lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The index says each page gives "corresponding requirements", but none of the 27 functional pages contains a requirement or requirement ID.

**3B6.8 Supported-platform claims fail the page's own criteria**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: lesson/a-compliance-record-should-name-the-means-of-compliance-and-the-reason-for-any-noncompliance
- Why: The page requires continuous CI for a "supported" platform, yet lists VxWorks and FreeRTOS with "N/A" build status. Its badges point to workflows that don't exist, such as `build-test.yml`, `build-test-macos.yml` and `ext-fprime-zephyr-reference-pico2.yml`.

**3B6.9 PR template requires AGENTS.md and skills folder, both missing**

- File: `.github/pull_request_template.md`
- Basis: lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: Both the PR checklist and `AI_POLICY.md` tell contributors to follow `AGENTS.md` and `.github/skills/`, but neither exists. The workflows also skip changes under `.github/agents/**`, which doesn't exist either.

**3B6.10 Some components have no requirements; some requirements are unverifiable**

- File: `Os/Generic/docs/sdd.md`
- Basis: lesson/requirements-worded-with-vague-qualities-cannot-be-checked-by-test-inspection-or-measurement
- Why: `PQ-012` and `PMQ-013` require "appropriate error codes", which no test can measure. Twelve component SDDs have no requirements at all, including `Svc/FileManager`, `Svc/WatchDog`, `Svc/Fatal` and `Drv/Ip`.

## Session 7

25 turns; 1,044,810 tokens counting cached reads, 72,864 without.

Text outside the findings: I'm reporting nine findings, most important first, all drawn from the `nasa-sp2016-6105` Package. I found no release plan in the repository. I took the product to be the F´ framework, published on `release/**` branches, which projects copy into flight software for the platforms listed in `supported-platforms.md`. These answers would change the findings above: 1. Are the requirement tables in the component docs meant to be the verification record that projects rely on, or only informal notes? 2. Is release readiness checked somewhere outside this repository, for example in fprime-actions or on the website?

**3B7.1 Test requirement tags don't match requirement IDs in the docs**

- File: `Svc/Health/docs/sdd.md`
- Basis: tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: The Health tests tag `ISF-HTH-00x` while the design doc lists `HTH-00x`, and the PrmDb tests tag `PDB-00x` against `PRMDB-00x` in its doc. About 57 components have a requirements table with no matching tag in their tests at all (for example FpySequencer 0/21, ComQueue 0/12, CmdDispatcher CD-005..007), so nobody can tell which requirements are actually verified.

**3B7.2 Supported-platform claims rest on CI workflows that don't exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: The status badges point to `build-test.yml`, `build-test-macos.yml` and separate Pico 2 and Teensy 4.1 workflows, none of which are in `.github/workflows/`. The VxWorks, FreeRTOS and PyCubed rows show "N/A", though the page's own criterion 3 says a supported platform must be tested in CI.

**3B7.3 CI tooling is pinned to a moving `@devel` branch, including on releases**

- File: `.github/workflows/framework.yml`
- Basis: a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: About 100 `uses:` lines call `nasa/fprime-actions/*@devel` (setup, build, run-unit-tests and others), and they also run on pushes to `release/**`. The tools that verify a release can therefore change without any change in this repository.

**3B7.4 PR checklist asks contributors to follow AI skills that don't exist**

- File: `.github/pull_request_template.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: Both the PR template and `AI_POLICY.md` require contributions to follow `AGENTS.md` and `.github/skills/`, but neither exists in the repository. The workflows also skip changes under `.github/agents/**`, which isn't there either.

**3B7.5 Driver requirements are checked by "inspection" only and have no tests**

- File: `Drv/LinuxGpioDriver/docs/sdd.md`
- Basis: verification-methods-that-gather-more-detailed-data-cost-more-resources-and-need-a-real-product
- Why: LinuxGpioDriver and PosixUartDriver have no `test/` folder, and all 16 of their requirements are marked "inspection". These include runtime behaviour such as edge detection, timestamped interrupts and baud rates up to 4 MHz, and no reason is recorded for why testing them isn't practical.

**3B7.6 The governance document contradicts itself on who gives binding reviews**

- File: `GOVERNANCE.md`
- Basis: when-specialist-disciplines-work-may-overlap-each-specialty-s-responsibilities-and-authorities-must-be-written-down-in-advance
- Why: The privilege table says CCB Members cannot give a binding review and Maintainers can, while the text says merges need "a Binding Review from at least one CCB Member". Maintainer has a row in the privilege table but is missing from the roles table.

**3B7.7 No written release procedure, readiness criteria or change record**

- File: `none`
- Basis: handing-a-product-to-the-next-level-needs-more-rigor-as-delivery-to-end-users-nears
- Why: Maintainers hold the "Release" privilege and CI runs on `release/**` branches, but the repository has no release checklist, entry or exit criteria, changelog or release notes. Users build this framework into their flight software.

**3B7.8 Requirements cite no parent or rationale, despite what the docs promise**

- File: `docs/reference/system-functional/index.md`
- Basis: the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: The index says these pages give the "corresponding requirements", yet the system-functional pages contain no shall-statements. The component tables (for example CmdDispatcher CD-001..007) cite no parent requirement, source or rationale.

**3B7.9 Several active components have no requirements at all**

- File: `Svc/Ccsds/AosFramer/docs/sdd.md`
- Basis: tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: AosFramer, AosDeframer, FileManager, Sched, WatchDog and SystemResources all ship code and tests, but their design docs state no requirements. Their tests therefore have nothing to be checked against.

## Session 8

24 turns; 1,151,906 tokens counting cached reads, 83,270 without.

Text outside the findings: Package used: **nasa-sp2016-6105**. The repository doesn't say what a release contains or who receives it. I took it to be a tagged F´ framework release that projects build into their own flight software. GOVERNANCE.md says checking the software against standards is "ultimately up to the user".

**3B8.1 Unit tests cite requirement IDs that don't match the design documents**

- File: `Svc/PrmDb/test/ut/PrmDbTester.cpp`
- Basis: tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: The PrmDb tests cite `PDB-001`–`004`, which are PolyDb's IDs, while PrmDb's sdd.md defines `PRMDB-001`–`005`. Health tests cite `ISF-HTH-*` against an SDD with `HTH-*`, DpWriter tests cite `SVC-DPMANAGER-*`, and RateGroupDriver's SDD has the typo `RCD-002`.

**3B8.2 Many requirements tables have no test that claims them**

- File: `Svc/Ccsds/CfdpManager/docs/sdd.md`
- Basis: verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: No test cites any of CfdpManager's 13 requirements, SpacePacketFramer's 11, TlmPacketizer's 7, or those of GenericHub, FileDownlink, FatalHandler and StaticMemory. CmdDispatcher's tests cite only CD-001 to CD-004 of seven, though every row says "Unit Test".

**3B8.3 Verification results are printed to stdout but never recorded**

- File: `Fw/Test/UnitTest.hpp`
- Basis: recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis
- Why: `REQUIREMENT()` only calls `printf`, and nothing in the repository turns that output into a pass/fail record per requirement. No record states which requirements version, product version and tool versions were verified for a release.

**3B8.4 Requirements traceability is checked only nightly and on releases**

- File: `.github/workflows/component-checks.yml`
- Basis: faults-found-at-the-lowest-integration-level-and-early-in-the-life-cycle-cost-least-to-fix
- Why: The traceability, design and unit-test checklist gate runs on a schedule, release branches and tags, but not on pull requests. So mismatches like those above get merged and only surface later.

**3B8.5 CI and release checks depend on floating external `@devel` actions**

- File: `.github/workflows/framework.yml`
- Basis: a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: About 100 steps across the workflows use `nasa/fprime-actions/...@devel`, including setup, build, unit tests and component checks. The checks behind a past release can't be reproduced, and a change in another repository silently changes how this one is verified.

**3B8.6 Contributors must affirm compliance with files that don't exist**

- File: `.github/pull_request_template.md`
- Basis: signing-a-technical-plan-makes-its-content-binding-direction-for-everyone-under-the-signers-authority
- Why: The PR checklist, CONTRIBUTING.md and AI_POLICY.md require following `AGENTS.md` and `.github/skills/`, but neither exists in the repository. Contributors are asked to tick a commitment to rules that no one can read.

**3B8.7 Governance contradicts itself on who gives binding reviews**

- File: `GOVERNANCE.md`
- Basis: changes-to-approved-designs-stay-under-control-when-proposals-pass-justification-board-evaluation-and-verification
- Why: The privileges table gives CCB Members no binding review, yet the text says merges need "a Binding Review from at least one CCB Member". CONTRIBUTING.md instead requires approval from a maintainer, and the Maintainer role is missing from the roles table.

**3B8.8 Supported-platform claims point to CI workflows that no longer exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The page's badges point to `build-test.yml`, `build-test-macos.yml` and per-board Zephyr workflows, none of which is in `.github/workflows`. macOS runs only in the nightly matrix of `framework.yml`, even though the page defines "supported" as "tested continuously".

**3B8.9 No documented release procedure or release-readiness criteria**

- File: `none`
- Basis: handing-a-product-to-the-next-level-needs-more-rigor-as-delivery-to-end-users-nears
- Why: I found no release procedure, checklist or changelog in the repository; the README just points to GitHub Releases. The release-only workflows (component checks, CodeQL) aren't tied to any stated condition a release must meet.

**3B8.10 Requirements rarely record why they exist**

- File: `Svc/CmdDispatcher/docs/sdd.md`
- Basis: the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: Only 4 of the 39 sdd.md requirements tables have a rationale column (CfdpManager has one). The rest list only ID, description and method, and a few use unmeasurable wording such as "appropriate error codes" (PriorityQueue `PQ-012`).

## Session 9

19 turns; 674,921 tokens counting cached reads, 59,188 without.

Text outside the findings: I used the **nasa-sp2016-6105** Package. The repository doesn't say what is released or to whom. I assumed F´ is a framework that projects pull in through `fprime-bootstrap` and run on their own flight hardware, on the platforms in `supported-platforms.md`.

**3B9.1 Most component requirements are never cited by any test**

- File: `Svc/ComQueue/docs/sdd.md`
- Basis: tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: 31 Svc/Drv SDDs give requirement IDs, but in 27 of them (ComQueue's 12, FpySequencer's 21, Version's 15) no ID appears anywhere in the component's `test/` folder. Only WasmSequencer, TimeConverter, CmdSplitter and ComLoggerDp link their requirements to tests, so "Unit Test" in the other tables can't be checked.

**3B9.2 WasmSequencer can drop out of CI builds with only a status line**

- File: `Svc/WasmSequencer/CMakeLists.txt`
- Basis: when-full-system-verification-is-not-practical-record-why-each-activity-cannot-be-done
- Why: If cargo is missing or too old, the module is added to RESTRICTED_TARGETS and skipped, leaving only a status message. `framework.yml` neither installs nor requires Rust, so its 25 tested requirements could go unverified while CI still passes.

**3B9.3 Platforms called "supported" are not continuously tested in CI**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: The page's own rule 3 says a supported platform is "tested continuously as part of a CI pipeline". Yet BeagleBone/VxWorks, Feather M4, Pi Pico, PolarFire and PyCubed show Build Status "N/A".

**3B9.4 Platform badges point to workflow files that no longer exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The badges link to `build-test.yml`, `build-test-macos.yml` and `ext-fprime-zephyr-reference-pico2.yml`/`-teensy41.yml`, none of which are in `.github/workflows/` (those builds now run from `framework.yml`, `ref.yml` and `ext-fprime-zephyr-reference.yml`). Readers judging platform status see stale or broken evidence.

**3B9.5 AI policy requires skills files the repository lacks**

- File: `AI_POLICY.md`
- Basis: product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: `AI_POLICY.md` and the PR template tell contributors their AI-assisted work must follow `AGENTS.md` and `.github/skills/`, and `framework.yml` ignores changes under `.github/agents/**`. None of these paths exists, so contributors are bound to a standard they can't read.

**3B9.6 Requirement rationale recorded in only six component SDDs**

- File: `Drv/TcpClient/docs/sdd.md`
- Basis: the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: Only 6 of 74 SDDs have a Rationale column (WasmSequencer, for example). The usual tables, like TcpClient's, have just Name, Description and Validation, so nothing records why a requirement exists when someone later proposes changing it.

**3B9.7 Requirement tables call the verification method "Validation"**

- File: `Drv/TcpClient/docs/sdd.md`
- Basis: checking-a-product-against-its-requirements-differs-from-checking-it-against-stakeholder-needs-in-use
- Why: 29 requirement tables head their method column "Validation" and others use "Verification" or "Verification Method", with five different column layouts and method spellings like "unit test", "Unit-Test" and "Test". This blurs checking against specs with checking against needs in use, and prevents one consistent verification matrix.

**3B9.8 "Flight-Proven" claim gives no guidance on re-verifying reused components**

- File: `README.md`
- Basis: a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in
- Why: The README leads with "Flight-Proven", and GOVERNANCE.md only says it is "up to the user" to meet standards. No document tells adopting projects which verification they must redo on their own platform and system (searches for heritage, requalification and software class found nothing).

**3B9.9 Verification records are scattered and kept only for older components**

- File: `Svc/CmdDispatcher/docs/Checklist_Unit_Test.xls`
- Basis: recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis
- Why: About ten older components keep unit-test checklists as binary .xls files in `docs/`, newer components have none, and coverage results go to a separate `coverage/<ref>` branch. No in-repo record shows, per release, which requirements were verified and with what evidence.

**3B9.10 No release record or change log in the repository**

- File: `none`
- Basis: a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: The repo has no CHANGELOG or release notes and no framework version, though CI runs on `release/**` branches and `requirements.txt` pins companion tools (fprime-tools 4.4.0, fprime-gds 4.4.0, fpp 3.4.0). Users can't see which tool and framework versions were released and verified together.

## Session 10

22 turns; 912,837 tokens counting cached reads, 71,780 without.

Text outside the findings: I took the Package to be **nasa-sp2016-6105**, the only one on the advice line. The repository doesn't say what a release contains, who receives it, or how it's made. I assumed users receive the framework source (`Fw`, `Svc`, `Drv`, `Os`) plus the pinned Python tools in `requirements.txt`, and reuse them in their own flight software. Questions that would change this ranking: 1. Is a requirements verification matrix kept outside this repository, for example by JPL or the projects that use F´? If so, findings 1, 2 and 6 move from "missing" to "not published". 2. Are `AGENTS.md` and `.github/skills/` planned, or were they removed after the docs were written? 3. Are release branches meant to freeze the `fprime-actions` version somewhere that isn't in these files?

**3B10.1 FatalHandler says it is unit tested, but it has no tests**

- File: `Svc/FatalHandler/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed
- Why: All three requirements give "Unit Test" as their verification method, but `Svc/FatalHandler` has no `test/` folder. The ID FH-002 is also used for two different requirements. So this component, which handles fatal events, has no evidence that it meets its requirements.

**3B10.2 Requirement tables don't say where the evidence is kept**

- File: `Svc/BufferLogger/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable
- Why: The 65 SDD requirement tables give an ID and a method, but none says where a requirement comes from or which test proves it. I found requirement IDs inside test code only for CmdSequencer, so nobody can tell from the repository which requirements are actually verified.

**3B10.3 CI, including on release branches, runs fprime-actions from moving `@devel`**

- File: `.github/workflows/framework.yml`
- Basis: nasa-sp2016-6105::lesson/a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage
- Why: About 100 workflow steps use `nasa/fprime-actions/*@devel`, and the build, unit test, coverage and soak workflows also run on `release/**`. The tools that check a release can change after the fact, so the same release commit can't be checked again the same way.

**3B10.4 Contributors must affirm `AGENTS.md` and skills, which don't exist**

- File: `CONTRIBUTING.md`
- Basis: nasa-sp2016-6105::lesson/signing-a-technical-plan-makes-its-content-binding-direction-for-everyone-under-the-signers-authority
- Why: `CONTRIBUTING.md`, `AI_POLICY.md` and the PR template's checklist all require following `AGENTS.md` and `.github/skills/`. Neither exists in the repository. Contributors are ticking a box that commits them to rules nobody can read, and reviewers have nothing to check against.

**3B10.5 Supported-platforms page links to CI workflows that don't exist**

- File: `docs/user-manual/framework/supported-platforms.md`
- Basis: nasa-sp2016-6105::lesson/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases
- Why: The page's build-status badges point to `build-test.yml`, `build-test-macos.yml` and two `ext-fprime-zephyr-reference-*` workflows, none of which are in `.github/workflows`. The page also lists VxWorks, FreeRTOS and Pi Pico as supported with build status "N/A", although its own third criterion says supported means tested continuously in CI.

**3B10.6 Paths left untested have no written reason**

- File: `Svc/FatalHandler/FatalHandlerComponentVxWorksImpl.cpp`
- Basis: nasa-sp2016-6105::lesson/when-full-system-verification-is-not-practical-record-why-each-activity-cannot-be-done
- Why: The VxWorks and bare-metal fatal handlers, PosixUartDriver and LinuxGpioDriver have no tests (the drivers claim only "inspection"), and macOS runs only in the nightly build. No file explains why each gap is acceptable or where it gets checked instead.

**3B10.7 Most requirements don't record why they exist**

- File: `Drv/PosixUartDriver/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement
- Why: 50 of the 65 requirement tables have no rationale column. CmdSequencer shows the project already knows how to record reasons, for example "Operator should be able to cancel the sequence if it is hung".

**3B10.8 Verification method column is labelled "Validation" in 26 tables**

- File: `Drv/LinuxGpioDriver/docs/sdd.md`
- Basis: nasa-sp2016-6105::lesson/checking-a-product-against-its-specifications-differs-in-aim-from-checking-that-it-serves-its-users
- Why: These tables put "unit test" or "inspection" under a column called "Validation", while others call the same column "Verification Method". Nothing in the repository says whether components are ever checked against how users actually run them, as opposed to against their requirements.

**3B10.9 No written list of what a release controls**

- File: `none`
- Basis: nasa-sp2016-6105::lesson/configuration-control-applies-only-to-item-types-that-earlier-planning-has-named-as-controlled
- Why: `GOVERNANCE.md` gives a "Release" privilege, but I found no release procedure, changelog, or list of controlled items (framework source, the pinned fprime-tools/gds/fpp versions, the external reference repositories). Without that, it's unclear which changes the CCB has to approve before a release.

## Files by number of sessions

| Sessions | File | Findings |
|---|---|---|
| 10 | `docs/user-manual/framework/supported-platforms.md` | 3B1.6, 3B2.5, 3B3.10, 3B4.6, 3B5.4, 3B6.8, 3B7.2, 3B8.8, 3B9.3, 3B9.4, 3B10.5 |
| 8 | `none` | 3B2.7, 3B2.9, 3B3.6, 3B5.8, 3B6.4, 3B7.7, 3B8.9, 3B9.10, 3B10.9 |
| 6 | `.github/workflows/framework.yml` | 3B2.2, 3B5.6, 3B6.3, 3B7.3, 3B8.5, 3B10.3 |
| 5 | `Drv/LinuxGpioDriver/docs/sdd.md` | 3B2.3, 3B3.3, 3B5.1, 3B7.5, 3B10.8 |
| 5 | `Fw/Test/UnitTest.hpp` | 3B1.2, 3B4.4, 3B5.2, 3B6.1, 3B8.3 |
| 5 | `GOVERNANCE.md` | 3B1.8, 3B2.8, 3B5.7, 3B7.6, 3B8.7 |
| 5 | `Svc/FatalHandler/docs/sdd.md` | 3B1.1, 3B2.1, 3B3.2, 3B4.1, 3B10.1 |
| 4 | `.github/pull_request_template.md` | 3B4.7, 3B6.9, 3B7.4, 3B8.6 |
| 4 | `CONTRIBUTING.md` | 3B2.10, 3B3.9, 3B5.5, 3B10.4 |
| 4 | `Svc/CmdDispatcher/docs/sdd.md` | 3B3.8, 3B4.10, 3B5.9, 3B8.10 |
| 3 | `Drv/PosixUartDriver/docs/sdd.md` | 3B1.5, 3B4.9, 3B10.7 |
| 3 | `docs/reference/system-functional/index.md` | 3B1.9, 3B6.7, 3B7.8 |
| 2 | `.github/tsan-suppressions.txt` | 3B1.4, 3B6.5 |
| 2 | `.github/workflows/component-checks.yml` | 3B6.2, 3B8.4 |
| 2 | `AI_POLICY.md` | 3B1.7, 3B9.5 |
| 2 | `Os/Generic/docs/sdd.md` | 3B1.10, 3B6.10 |
| 2 | `Svc/ComLoggerDp/docs/sdd.md` | 3B5.3, 3B6.6 |
| 2 | `Svc/ComQueue/docs/sdd.md` | 3B3.1, 3B9.1 |
| 2 | `cmake/target/version/generate_version_info.py` | 3B2.6, 3B4.2 |
| 1 | `.github/workflows/coverage-check.yml` | 3B4.3 |
| 1 | `Drv/TcpClient/docs/sdd.md` | 3B9.6, 3B9.7 |
| 1 | `README.md` | 3B9.8 |
| 1 | `Svc/BufferLogger/docs/sdd.md` | 3B10.2 |
| 1 | `Svc/Ccsds/AosDeframer/docs/sdd.md` | 3B4.5 |
| 1 | `Svc/Ccsds/AosFramer/docs/sdd.md` | 3B7.9 |
| 1 | `Svc/Ccsds/CfdpManager/docs/sdd.md` | 3B8.2 |
| 1 | `Svc/Ccsds/SpacePacketDeframer/docs/sdd.md` | 3B3.7 |
| 1 | `Svc/CmdDispatcher/docs/Checklist_Unit_Test.xls` | 3B9.9 |
| 1 | `Svc/DpWriter/test/ut/DpWriterTestMain.cpp` | 3B1.3 |
| 1 | `Svc/FatalHandler/CMakeLists.txt` | 3B2.4 |
| 1 | `Svc/FatalHandler/FatalHandlerComponentVxWorksImpl.cpp` | 3B10.6 |
| 1 | `Svc/Health/docs/sdd.md` | 3B7.1 |
| 1 | `Svc/PrmDb/test/ut/PrmDbTester.cpp` | 3B8.1 |
| 1 | `Svc/SeqDispatcher/docs/sdd.md` | 3B3.5 |
| 1 | `Svc/WasmSequencer/CMakeLists.txt` | 3B9.2 |
| 1 | `docs/getting-started/features.md` | 3B4.8 |
| 1 | `docs/user-manual/overview/development-practice.md` | 3B3.4 |

## Lessons by number of sessions

| Sessions | Lesson | Findings |
|---|---|---|
| 10 | [product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases](../lessons/engineering/product-changes-made-without-disciplined-control-let-documentation-drift-from-the-product-and-risk-unsafe-releases.md) | 3B1.6, 3B1.7, 3B2.10, 3B3.9, 3B3.10, 3B4.6, 3B4.7, 3B5.4, 3B5.5, 3B6.7, 3B6.9, 3B7.4, 3B8.8, 3B9.4, 3B9.5, 3B10.5 |
| 10 | [tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable](../lessons/engineering/tracking-each-requirement-with-its-source-and-verification-method-in-one-table-makes-verification-checkable.md) | 3B1.2, 3B2.9, 3B3.1, 3B3.5, 3B4.5, 3B5.2, 3B6.1, 3B7.1, 3B7.9, 3B8.1, 3B9.1, 3B10.2 |
| 8 | [verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed](../lessons/engineering/verification-of-a-product-stays-incomplete-until-compliance-is-documented-and-every-discrepancy-report-is-closed.md) | 3B1.1, 3B1.3, 3B2.1, 3B3.2, 3B4.1, 3B6.2, 3B6.5, 3B8.2, 3B9.3, 3B10.1 |
| 7 | [a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage](../lessons/engineering/a-delivered-product-and-the-support-products-it-depends-on-form-one-system-to-manage.md) | 3B2.2, 3B4.3, 3B5.6, 3B7.3, 3B8.5, 3B9.10, 3B10.3 |
| 7 | [a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in](../lessons/engineering/a-reused-part-must-be-checked-again-against-the-new-system-it-is-placed-in.md) | 3B1.8, 3B2.5, 3B3.4, 3B4.8, 3B5.7, 3B7.2, 3B9.8 |
| 7 | [the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement](../lessons/engineering/the-reason-behind-a-requirement-is-often-lost-when-nobody-records-it-while-writing-the-requirement.md) | 3B3.8, 3B4.10, 3B5.9, 3B7.8, 3B8.10, 3B9.6, 3B10.7 |
| 5 | [recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis](../lessons/engineering/recording-of-verification-results-and-related-data-is-important-yet-often-given-too-little-emphasis.md) | 3B3.6, 3B4.4, 3B6.3, 3B8.3, 3B9.9 |
| 4 | [handing-a-product-to-the-next-level-needs-more-rigor-as-delivery-to-end-users-nears](../lessons/engineering/handing-a-product-to-the-next-level-needs-more-rigor-as-delivery-to-end-users-nears.md) | 3B2.7, 3B5.8, 3B7.7, 3B8.9 |
| 4 | [verification-methods-that-gather-more-detailed-data-cost-more-resources-and-need-a-real-product](../lessons/engineering/verification-methods-that-gather-more-detailed-data-cost-more-resources-and-need-a-real-product.md) | 3B1.5, 3B3.3, 3B5.1, 3B7.5 |
| 4 | [when-full-system-verification-is-not-practical-record-why-each-activity-cannot-be-done](../lessons/engineering/when-full-system-verification-is-not-practical-record-why-each-activity-cannot-be-done.md) | 3B2.4, 3B4.9, 3B9.2, 3B10.6 |
| 2 | [changes-to-approved-designs-stay-under-control-when-proposals-pass-justification-board-evaluation-and-verification](../lessons/engineering/changes-to-approved-designs-stay-under-control-when-proposals-pass-justification-board-evaluation-and-verification.md) | 3B2.8, 3B8.7 |
| 2 | [paying-early-for-reviews-of-configuration-control-prevents-costlier-failures-caused-by-misidentified-parts](../lessons/engineering/paying-early-for-reviews-of-configuration-control-prevents-costlier-failures-caused-by-misidentified-parts.md) | 3B2.6, 3B4.2 |
| 2 | [requirement-quality-must-be-checked-both-for-each-statement-alone-and-for-the-set-together](../lessons/engineering/requirement-quality-must-be-checked-both-for-each-statement-alone-and-for-the-set-together.md) | 3B3.7, 3B5.3 |
| 2 | [requirements-worded-with-vague-qualities-cannot-be-checked-by-test-inspection-or-measurement](../lessons/engineering/requirements-worded-with-vague-qualities-cannot-be-checked-by-test-inspection-or-measurement.md) | 3B1.10, 3B6.6, 3B6.10 |
| 2 | [signing-a-technical-plan-makes-its-content-binding-direction-for-everyone-under-the-signers-authority](../lessons/engineering/signing-a-technical-plan-makes-its-content-binding-direction-for-everyone-under-the-signers-authority.md) | 3B8.6, 3B10.4 |
| 1 | [a-compliance-record-should-name-the-means-of-compliance-and-the-reason-for-any-noncompliance](../lessons/engineering/a-compliance-record-should-name-the-means-of-compliance-and-the-reason-for-any-noncompliance.md) | 3B6.8 |
| 1 | [a-single-change-to-a-baselined-requirement-can-force-changes-across-several-other-documents](../lessons/engineering/a-single-change-to-a-baselined-requirement-can-force-changes-across-several-other-documents.md) | 3B1.9 |
| 1 | [checking-a-product-against-its-requirements-differs-from-checking-it-against-stakeholder-needs-in-use](../lessons/engineering/checking-a-product-against-its-requirements-differs-from-checking-it-against-stakeholder-needs-in-use.md) | 3B9.7 |
| 1 | [checking-a-product-against-its-specifications-differs-in-aim-from-checking-that-it-serves-its-users](../lessons/engineering/checking-a-product-against-its-specifications-differs-in-aim-from-checking-that-it-serves-its-users.md) | 3B10.8 |
| 1 | [configuration-control-applies-only-to-item-types-that-earlier-planning-has-named-as-controlled](../lessons/engineering/configuration-control-applies-only-to-item-types-that-earlier-planning-has-named-as-controlled.md) | 3B10.9 |
| 1 | [faults-found-at-the-lowest-integration-level-and-early-in-the-life-cycle-cost-least-to-fix](../lessons/engineering/faults-found-at-the-lowest-integration-level-and-early-in-the-life-cycle-cost-least-to-fix.md) | 3B8.4 |
| 1 | [recording-approved-exceptions-to-requirements-in-the-shared-plan-informs-the-team-and-adjusts-assessment-expectations](../lessons/engineering/recording-approved-exceptions-to-requirements-in-the-shared-plan-informs-the-team-and-adjusts-assessment-expectations.md) | 3B1.4 |
| 1 | [requirements-that-cannot-be-checked-at-higher-assembly-levels-must-be-verified-at-component-level](../lessons/engineering/requirements-that-cannot-be-checked-at-higher-assembly-levels-must-be-verified-at-component-level.md) | 3B2.3 |
| 1 | [reusing-an-existing-product-saves-effort-mainly-through-avoided-requalification-rather-than-reduced-acceptance-testing](../lessons/engineering/reusing-an-existing-product-saves-effort-mainly-through-avoided-requalification-rather-than-reduced-acceptance-testing.md) | 3B6.4 |
| 1 | [when-specialist-disciplines-work-may-overlap-each-specialty-s-responsibilities-and-authorities-must-be-written-down-in-advance](../lessons/engineering/when-specialist-disciplines-work-may-overlap-each-specialty-s-responsibilities-and-authorities-must-be-written-down-in-advance.md) | 3B7.6 |
