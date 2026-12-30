You prepare cases for an adviser. Work by reading. Read only this file and the six passage files you are given. Write exactly six files, the input files you are given, and change nothing else anywhere. Run no command.

## What you are given

Six passage files. A passage recounts in one paragraph what one section of a book tells: what people did, or what the author of the book holds.

## What to write for each passage

An input file with two parts: the situation, and one question a person in that situation puts to an adviser.

**The asker.**
- Where the passage names people who act, the asker is one of them, at a moment in the passage at which that person has a decision still to take.
- Where the passage recounts what an author holds and no named person has a decision to take, the asker is a person of the kind the author's account is about (for example a teacher, or a woman choosing what to wear), who has the passage before them.

**The situation.**
- Copy the passage's sentences word for word, in their order.
- Where the asker is a person named in the passage: leave out everything that tells what was decided or what happened after the asker's moment. Where one sentence tells both what came before and what came after, keep only the words that tell what came before, changed no more than grammar requires.
- Where the asker is not named in the passage: copy the passage whole.
- Add no sentence and no fact.

**The question.**
- One or two sentences, in the first person and the present tense, 20 to 50 words.
- It says who is asking and names the decision that person faces: what to do, how to choose, or how to prepare.
- It uses the names of people and places as the passage gives them, and the ordinary terms of the passage's field.
- It adds no fact that is not in the situation, and it contains no advice and no answer.
- It does not ask about the book, its author, or what would have happened.

## The input file

```
# The situation
<the paragraph>

# The question
<the question>
```

Nothing else in the file.

When done, answer with, for each passage: who the asker is, and the words of the passage you left out (or "none").
