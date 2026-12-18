---
name: handover
description: Writes (or updates) a file called handover.md in the working directory that records everything done so far, so a fresh agent can continue without reading the whole chat. Use this whenever the user says "handover", "hand over", "write a handover", "save where we are", "wrap up", "I'm switching chats", "continue later", "pick this up tomorrow", or asks for a progress summary meant for another session or agent. Also use it at the START of a session when handover.md already exists in the working directory, to read it and resume from it instead of asking the user to repeat themselves.
---

# Handover

Long chats are expensive to re-read and easy to misread. A handover file is a short, accurate snapshot of the work, so the next agent (which has none of this conversation in its head) can open one file and know exactly where to continue.

The file is always called `handover.md` and lives in the working directory (the folder you are currently working in; `pwd` shows it). Using one fixed name and place means any future session knows where to look without being told.

## Two modes

### 1. Writing the handover (the user asks for it, or work is ending)

1. **Check reality before writing.** Do not rely on memory of the chat. List the working directory, and if it is a git repo run `git status` and `git log --oneline -10`. Read any file you are about to claim you created or changed. A handover that says a file exists when it doesn't is worse than no handover, because the next agent will trust it.
2. **If `handover.md` already exists, read it first**, then update it rather than starting from scratch. Rewrite the status sections so they describe *now*, and add one line to the History section for this session. This keeps the file current without growing forever.
3. **Write the file with the Write tool** using the structure below.
4. **Tell the user briefly** that it's saved, where, and what the first next step is. Don't paste the whole file back into chat.

### File structure

Use these headings, in this order. Skip a section only if it truly has nothing to say (write "None" so the reader knows it wasn't forgotten).

```markdown
# Handover

_Last updated: <date and time>_

## Goal
One or two sentences: what the user is trying to achieve overall, and who it is for.

## Current status
One short paragraph: how far along things are, in plain words.

## Done
- Concrete things completed, newest last. Name files, features, or fixes.

## In progress
- Anything started but not finished, and exactly where it stopped.

## Not started
- Known remaining work.

## Decisions and why
- Choices made (stack, naming, design, approach) with the reason, so the next agent does not reopen them or contradict them.

## Files and locations
- `path/to/file` : what it is, and whether it was created, changed, or is untouched.

## How to run / test
- Exact commands to install, start, build, or test, and what success looks like.

## Problems and open questions
- Bugs, blockers, things the user still needs to answer, things that were tried and failed (so they are not tried again).

## User preferences and constraints
- How the user wants to work (e.g. wants things explained before files are handed over), limits (budget, tools, deadlines), and anything they said to avoid.

## Next steps
1. The very next action, specific enough to start immediately.
2. Then the following steps, in order.

## History
- <date>: one line on what this session did.
```

### Writing guidance

- **Be specific, not vague.** "Login form validates email but the submit handler is still a stub in `src/auth.ts`" helps; "worked on login" does not.
- **Put the reason next to the decision.** Without the why, the next agent either re-debates it or breaks it.
- **Record failures.** What was tried and didn't work saves the next agent from repeating it.
- **Make Next steps the most reliable part.** It's what the reader acts on first. The first item should be doable with no further questions.
- **Keep it scannable.** Short bullets, real paths and commands in code formatting. Aim for something readable in about two minutes; link to files instead of copying their contents.
- **Never put secrets in it.** No passwords, API keys, tokens, or private keys. Say where they are configured (e.g. "key is in `.env`") without the value.
- **Separate fact from guess.** If you are unsure whether something works, say "untested" rather than implying it does.

### 2. Resuming from a handover (a session starts and handover.md exists)

1. Read `handover.md` in full before doing anything else.
2. Briefly tell the user where things stand and what you plan to do next (one or two sentences), then continue from **Next steps**. Don't ask the user to re-explain what the file already covers.
3. Spot-check one or two claims against the real files (e.g. that a named file exists), since the project may have changed since it was written. If something doesn't match, trust the files, and note the correction when you update the handover.
4. Respect everything under **Decisions** and **User preferences** unless the user says otherwise.
5. When you finish your own work, update `handover.md` using mode 1.
