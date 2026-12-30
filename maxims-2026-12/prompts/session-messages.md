# The message that started each session

Each session was started with a short message that named its instruction file and its own
files. The messages differ only in the run number. `<run folder>` stands for the folder of one
run and `<runs folder>` for the folder that held all of them; the real messages held paths on
the machine that ran the trial, and those are not printed.

## Writing session

```
Read the file `<run folder>/instruction.md` whole and do exactly what it says. Read no other file in that folder but the input file.

- Input file: `<run folder>/input.md`
- `<q>` is the command `python3 <runs folder>/q.py <run number>`
- Advice file: `<run folder>/advice.md`

Run one plain shell command per call (no loops, pipes or heredocs). If a command's output is too large to show and is saved to a file, read that saved file with the Read tool (use `limit` and `offset` in windows of 400 lines for files over 500 lines). When done, answer with one sentence: that the Advice file is written.
```

`instruction.md` was [`writing-lessons.md`](writing-lessons.md) or
[`writing-maxims.md`](writing-maxims.md). The folder and the run number name neither the kind
of record nor the trial.

## Checking session

```
Read the file `<runs folder>/checking.md` whole and do exactly what it says.

- Check file: `<run folder>/check.md`
- Verdict file: `<run folder>/verdicts.md`

Read no other file. If the check file is over 500 lines, read it with the Read tool in windows of 400 lines (`limit` and `offset`). When done, answer with one sentence: that the verdict file is written.
```

`checking.md` is [`checking.md`](checking.md).
