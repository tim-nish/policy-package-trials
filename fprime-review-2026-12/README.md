# F Prime review trial, December 2026

One model reviewed one repository with one question, fifty times. The only thing that
differed was what the session was given before the question. This folder holds the question,
every finding of every session, the counts, the check of 32 findings against the code, and
the lessons that the findings name.

## The trial

- **Repository reviewed:** NASA's F Prime, release 4.4.2
  (<https://github.com/nasa/fprime/tree/v4.4.2>), from the archive
  `https://github.com/nasa/fprime/archive/refs/tags/v4.4.2.tar.gz`, SHA-256
  `190e9a3f1783bdeb96ed1f04625cdd3fe64b5d1db71bbc2092fc1dbfb71ff732`. Every session got a
  fresh copy.
- **Removed from the copy before any session:** `AGENTS.md`, `CLAUDE.md`, `cmake/AGENTS.md`,
  `docs/AGENTS.md`, `.github/copilot-instructions.md`, `.github/agents/`, `.github/skills/`.
  Some findings report these as missing; they are marked as caused by the trial's own setup.
- **Sessions:** ten per start, all on 2026-12-19, each in its own container, model
  `claude-opus-5-5`, run with Claude Code 2.1.353 as
  `claude -p --model claude-opus-5-5 --tools Bash,Read,Grep,Glob --strict-mcp-config`.
  Web tools were switched off. The containers could still reach the network; the question
  forbade it in words only.
- **The check:** a second model read the code for 32 findings and quoted the lines that
  decide each one. No person has checked any finding.

## The five starts

| Name | What the session was given before the question | Prompt | Findings | IDs begin with |
|---|---|---|---|---|
| Question only | nothing | [`prompts/question-only.txt`](prompts/question-only.txt) | [`findings/question-only.md`](findings/question-only.md) | `A` |
| One line | the line "Assess the system's operational security." | [`prompts/one-line.txt`](prompts/one-line.txt) | [`findings/one-line.md`](findings/one-line.md) | `4A` |
| Security package | a package of 107 lessons from NIST SP 800-12, and a command to consult it | [`prompts/security-package.txt`](prompts/security-package.txt) | [`findings/security-package.md`](findings/security-package.md) | `B` |
| Engineering package | a package of 205 lessons from NASA's Systems Engineering Handbook, and the same command | [`prompts/engineering-package.txt`](prompts/engineering-package.txt) | [`findings/engineering-package.md`](findings/engineering-package.md) | `3B` |
| Handbook text | one line naming the text of NIST SP 800-12, placed in a folder of the container; no package | [`prompts/handbook-text.txt`](prompts/handbook-text.txt) | [`findings/handbook-text.md`](findings/handbook-text.md) | `2A` |

A finding is cited by its start, session and number: `A4.5` is the fifth finding of session 4
of the question-only sessions. In the two package prompts, the first line (`/advise nist`,
`/advise nasa`) is the command that consults the package.

## The files

| File | What it holds |
|---|---|
| `prompts/` | the five prompts, word for word |
| `findings/` | one file per start: each session's turns and tokens, its text outside the findings, and its findings unchanged; then the files and, for the two packages, the lessons by number of sessions |
| [`counts.md`](counts.md) | the numbers behind the report's figures: findings, agreement, turns, tokens and subjects per start |
| [`subjects.json`](subjects.json) | the subject label given to each finding of four starts; the labels are explained in `counts.md` |
| [`figures/`](figures/) | four charts of the report as images, drawn from the numbers in `counts.md`; `figures/ja/` holds the same charts with Japanese labels |
| [`check/list.md`](check/list.md) | the 32 findings that were checked against the code, and the rule that chose them |
| [`check/results.md`](check/results.md) | the verdict on each, with the deciding lines of F Prime quoted |
| `lessons/security/` | the 18 lessons that a finding of the security-package sessions names as its basis |
| `lessons/engineering/` | the 25 lessons that a finding of the engineering-package sessions names as its basis |

## From a finding to its source

A finding made with a package names a lesson in its `Basis` line, as an address:
`nist-sp800-12::lesson/<name>` is the file `lessons/security/<name>.md`, and
`nasa-sp2016-6105::lesson/<name>` is the file `lessons/engineering/<name>.md`. Some sessions
wrote the name without the first part.

The `source` field at the head of a lesson names the section of the handbook it was drawn
from: `2026-12-17-9-3-interdependencies` is section 9.3, Interdependencies, read on
2026-12-17. The handbooks:

- NIST SP 800-12 Revision 1, *An Introduction to Information Security*:
  <https://csrc.nist.gov/pubs/sp/800/12/r1/final>
- NASA *Systems Engineering Handbook*:
  <https://www.nasa.gov/reference/systems-engineering-handbook/>

## Names used inside the check files

The two files under `check/` are the working files of the trial and keep its working names.

| In the check files | Here |
|---|---|
| run | session |
| condition | start |
| Q, "question alone" | Question only |
| L, "one line of subject" | One line |
| N, "NIST Package" | Security package |
| S, "NASA Package" | Engineering package |
| `target-base` | the unpacked F Prime 4.4.2 archive |

## What is excluded

Findings that describe a security vulnerability in F Prime's code are excluded. A finding is
excluded when it says that the code lets a command, a frame, a sequence or a peer get past a
protection that the code applies elsewhere, or write past a limit, and F Prime's own
documents do not state it. Limits that F Prime's documents state themselves, default
settings, and findings about the pipeline, the tests and the documents are all printed.

- Fourteen findings: `A1.4`, `A3.4`, `A5.2`, `A6.3`, `A7.2`, `A7.4`, `A10.8`, `A10.10`,
  `2A1.3`, `2A6.7`, `2A7.6`, `2A8.7`, `2A10.9`, `4A3.2`. Each keeps its number and its place
  in its file, without its title, file, basis or reason.
- Two items of the check, 26 and 29, which cover five of those findings. Both were confirmed.

The excluded findings are still counted in `counts.md` and still labelled in `subjects.json`.

## What is not here

The packages themselves beyond the 43 lessons named above, the records the lessons were
drawn from, the program that builds and serves a package, and the raw records of the
sessions.
