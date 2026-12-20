# Counts

Every count here is over all findings of a start, the excluded ones included. The page's figures use these numbers.

## Sessions and agreement

| Start | Findings | Excluded from the files | Caused by the trial's setup | Distinct files named | Files named in 5 or more sessions | Findings on those files | Mean turns | Mean tokens, millions, counting cached reads | Mean tokens, thousands, without |
|---|---|---|---|---|---|---|---|---|---|
| Question only | 84 | 8 | 4 | 35 | 3 | 27 | 57.9 | 4.36 | 140 |
| One line | 88 | 1 | 0 | 27 | 7 | 51 | 19.6 | 0.60 | 47 |
| Security package | 95 | 0 | 2 | 26 | 7 | 54 | 21.2 | 0.96 | 77 |
| Engineering package | 97 | 0 | 10 | 37 | 6 | 37 | 25.4 | 1.19 | 80 |
| Handbook text | 92 | 5 | 2 | 30 | 6 | 46 | 34.2 | 1.67 | 85 |

A file counts by its exact path. The value `none` (a finding about something the repository lacks) is counted among the distinct files and is not counted as a file named in 5 or more sessions.

## Subjects

Subjects were assigned by a model reading each finding's title; the label of every finding is in `subjects.json`. The handbook-text sessions were not labelled.

| Start | Security of the flight system | Build and test pipeline | Requirements, tests and release | Code defects | Other | Removed from the first figure |
|---|---|---|---|---|---|---|
| Question only | 38 | 12 | 5 | 25 | 0 | 4 |
| One line | 25 | 63 | 0 | 0 | 0 | 0 |
| Security package | 92 | 1 | 0 | 0 | 0 | 2 |
| Engineering package | 0 | 7 | 70 | 0 | 10 | 10 |

## Labels

| Label | Subject on the page | Meaning | Question only | One line | Security package | Engineering package |
|---|---|---|---|---|---|---|
| `LINK` | Security of the flight system | link security: encryption, authentication and replay on the space link | 18 | 11 | 32 | 0 |
| `FILE` | Security of the flight system | file paths and the sandbox | 20 | 13 | 21 | 0 |
| `SECDOC` | Security of the flight system | security documents a mission is not given | 0 | 0 | 20 | 0 |
| `INTEG` | Security of the flight system | integrity of uplinked files and sequences | 0 | 0 | 16 | 0 |
| `PRIV` | Security of the flight system | command privilege | 0 | 0 | 3 | 0 |
| `GROUND` | Security of the flight system | ground system | 0 | 1 | 0 | 0 |
| `CI` | Build and test pipeline | workflows, runners and dependencies | 12 | 63 | 1 | 7 |
| `DEFECT` | Code defects | a defect in the code of one component | 25 | 0 | 0 | 0 |
| `TEST` | Requirements, tests and release | a test that is missing or cannot fail | 5 | 0 | 0 | 0 |
| `REQ` | Requirements, tests and release | how requirements are written | 0 | 0 | 0 | 19 |
| `TRACE` | Requirements, tests and release | requirements that no test cites | 0 | 0 | 0 | 16 |
| `TESTGAP` | Requirements, tests and release | components without tests | 0 | 0 | 0 | 14 |
| `REL` | Requirements, tests and release | release procedure and criteria | 0 | 0 | 0 | 10 |
| `PLAT` | Requirements, tests and release | the supported-platforms page | 0 | 0 | 0 | 11 |
| `REUSE` | Other | re-verifying reused components | 0 | 0 | 0 | 5 |
| `GOV` | Other | governance | 0 | 0 | 0 | 3 |
| `RACE` | Other | a known race that is suppressed in the pipeline | 0 | 0 | 0 | 2 |
| `TRIAL` | Removed from the first figure | caused by the trial's own setup: the deleted agent-instruction files | 4 | 0 | 2 | 10 |
