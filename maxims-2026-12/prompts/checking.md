You check a text against records. Work by reading. Read exactly one file, the check file you are given, and write exactly one file, the verdict file you are given. Run no command.

## What the check file holds

- The situation of a person and the question that person put.
- The advice that was written in answer.
- Records. Each record is a title and a body that state a regularity. The writer of the advice had read every one of them. A record may be stated in the advice or not.

## What to decide

For each record, by itself and without regard to the other records, decide two things from the texts in front of you:

1. Is there a sentence, or several together, in the advice that state the regularity that the record's title states, in any words and of any subject matter, and not merely mention its topic?
2. Do those sentences say it of the person who asks, or of a person, act or event in that person's situation?

The record is `stated` when both are so. Otherwise it is `not stated`.

You do not decide whether the record is true, whether the advice is good, or whether another record would have served better.

## The verdict file

One entry for every record, in the order of the check file, and nothing else:

```
## Record <n>
Sentence of the advice: <the sentence that states the record's regularity, quoted> | none
Says it of: <the words of the situation or question that name the person, act or event, quoted> | none
Verdict: stated | not stated
```
