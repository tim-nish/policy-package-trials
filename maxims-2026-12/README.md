# Maxims trial, December 2026

Six questions were each put to two packages built from books on other subjects. Every
question was answered three times by a session that saw only the package's lessons and three
times by a session that saw only its maxims. This folder holds the instructions, the six
inputs, all 72 pieces of advice, the verdict on every record a session read, the counts, and
the lessons and maxims that the sessions read.

A maxim is a lesson restated by a model with the vocabulary of the lesson's source removed.
Every lesson of the three packages has one maxim. How a maxim is made is not described here.

## The trial

- **Hypothesis:** using maxims and not lessons for advice lets a package bring more of its
  records into the advice. "More" is counted as records reflected in the advice.
- **Packages:**

  | Package | Called here | Source | Lessons |
  |---|---|---|---|
  | `woman-as-decoration` | dress | Emily Burbank, *Woman as Decoration* (1917), <https://www.gutenberg.org/ebooks/18901> | 93 |
  | `mahan-sea-power` | naval history | A. T. Mahan, *The Influence of Sea Power upon History, 1660–1783* (1890) | 193 |
  | `dewey-how-we-think` | thinking | John Dewey, *How We Think* (1910), <https://www.gutenberg.org/ebooks/37423> | 104 |

- **Inputs:** two passages of each book were drawn by lot. A passage is a one-paragraph
  summary of one section of the book. A session that knew nothing of the trial turned each
  passage into an input by [`prompts/input-writing.md`](prompts/input-writing.md): the
  situation, and a question that a person in that situation puts.
- **Cases:** each input went only to the two packages built from the *other* books: 12 cases.
- **Runs:** each case ran three times with lessons only and three times with maxims only: 72
  runs, in an order drawn by lot. All sessions ran on 2026-12-30 on Claude Opus, as sessions
  started from Claude Code. The exact model version was not recorded.
- **One run** is three steps.
  1. A writing session receives the input and a command that prints the titles of one kind
     of record of one package. It selects titles that bear on the question.
  2. It reads every selected record whole with the same command and writes advice to the
     person who asks. The advice names no record. The command logs which records were read.
  3. A checking session receives the input, the advice and every record the writing session
     read, in an order drawn by lot. For each record it gives `stated` or `not stated`. It is
     told nothing about the trial or the kind of record.
- **Reflected:** a record is reflected in a piece of advice when the writing session read it
  whole and the checking session gave it `stated`. No person has checked a verdict.
- **Not empty sessions:** each session ran inside the author's working environment and
  received that environment's standing instructions along with the instruction printed
  here. Both kinds of record ran under the same conditions.

## The six inputs

| Input | From the book on | Short name in the report |
|---|---|---|
| [`dewey2`](inputs/dewey2.md) | thinking | Number lessons with blocks or figures |
| [`dewey5`](inputs/dewey5.md) | thinking | When to state a formal method |
| [`mahan2`](inputs/mahan2.md) | naval history | Alberoni after the arrest |
| [`mahan6`](inputs/mahan6.md) | naval history | The emperor's rebuilt navy |
| [`wad3`](inputs/wad3.md) | dress | Rhinestones with diamonds |
| [`wad5`](inputs/wad5.md) | dress | Rubies with a green gown |

The two inputs from naval history recount events; their situation stops before the passage
tells what was decided. The four others recount what the author holds, and their situation is
the passage whole.

## The files

| File | What it holds |
|---|---|
| [`prompts/writing-lessons.md`](prompts/writing-lessons.md), [`prompts/writing-maxims.md`](prompts/writing-maxims.md) | the instruction of the writing session; the two differ only in the word "Lesson" or "Maxim" |
| [`prompts/checking.md`](prompts/checking.md) | the instruction of the checking session, word for word |
| [`prompts/input-writing.md`](prompts/input-writing.md) | the instruction that turned the six passages into inputs, word for word |
| [`prompts/session-messages.md`](prompts/session-messages.md) | the short message that started each session |
| `inputs/` | the six inputs |
| [`runs.md`](runs.md), [`runs.json`](runs.json) | which run is which input, package, kind of record and repeat |
| `runs/<run>/advice.md` | the advice, unchanged |
| `runs/<run>/read.json` | the records the writing session read whole, and the number each had in the check |
| `runs/<run>/verdicts.md` | the checking session's verdicts, unchanged; absent for runs `37`, `47` and `66`, which read no record |
| `titles/<package>-lessons.txt`, `titles/<package>-maxims.txt` | the list of titles as the command printed it to the writing session |
| `titles/<package>-maxim-and-lesson.md` | for each maxim, the lesson it was written from |
| `records/<package>/lessons/`, `records/<package>/maxims/` | every record that some run read whole, as the command printed it: 95 lessons and 167 maxims |
| [`counts.md`](counts.md) | all numbers of the report |
| [`count.py`](count.py) | the program that writes `counts.md` from the files above |
| [`figures/`](figures/) | the report's figures as images: three charts drawn from the numbers in `counts.md` (`reflected-by-package`, `reflected-by-case`, `read-and-reflected`), the diagram of one run (`one-run`), and one lesson beside its maxim (`lesson-and-maxim`); `figures/ja/` holds the three charts with Japanese labels |
| [`extra-session.md`](extra-session.md) | one session run after the trial and quoted in the report; it is in none of the counts |

## From a number to its source

Take the case `mahan2` put to the package on dress, with maxims only, first repeat.
[`runs.md`](runs.md) gives it the run number `26`.

- [`runs/26/read.json`](runs/26/read.json) lists 14 maxims under `read`. Under `records`,
  record 1 is `an-outcome-needing-two-joint-contributions-fails-when-pride-in-one-blinds-care-for-the-other`.
- That maxim is the file of the same name under `records/woman-as-decoration/maxims/`.
- [`runs/26/verdicts.md`](runs/26/verdicts.md) gives record 1 `stated` and quotes the sentences
  of [`runs/26/advice.md`](runs/26/advice.md) that state it.
- Nine of the 14 records have `stated`, so this run counts 14 records read and 9 reflected.
  [`counts.md`](counts.md) shows them in the row `mahan2 -> dress`: `9` is the first of the
  three repeats under "Maxims only" in table 1, and `14` in table 2.

The file the checking session read is not printed, because it repeats three things that are
here: the input, the advice, and the records of `read.json` in the order of their numbers.

## Names used inside the files

The instructions, the lists of titles and the session messages keep the words of the trial.

| In those files | Here |
|---|---|
| Package | package |
| Lesson, Maxim | lesson, maxim |
| Unit | a record: a lesson or a maxim |
| Advice, Advice file | the advice written by the writing session |
| `<q>` | the command that prints the titles or the named records of the run's package |
| `<package>::lesson/<name>`, `<package>::maxim/<name>` | the record `<name>` of that package; the file `records/<package>/lessons/<name>.md` or `records/<package>/maxims/<name>.md` |
| run | one writing session together with its checking session |

A title appears in the lists as a name: the title in lower case with hyphens.

## What was changed for this folder

- One word, the name of the program that holds the packages, was removed from the first
  sentence of the two writing instructions. Nothing else in the four instructions was changed.
- The session messages held paths on the machine that ran the trial. They are printed once
  each, with the paths replaced by `<run folder>` and `<runs folder>`.
- `read.json` is the trial's own file with two fields renamed.
- `count.py` was changed to read this folder's layout and to use this folder's words. It
  gives the same numbers as the program that counted the trial.

## What is not here

The packages beyond the 262 records named above, the text of the books and the six passages
as summarised, the command `<q>` and the programs that drew the lots and built the check
files, the plan of the trial, and the raw records of the sessions.
