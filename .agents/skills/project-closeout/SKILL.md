---
name: project-closeout
description: Save a project handover and pause when the user ends a work session with “that's all for now”, “thats all for now”, or explicitly asks to save progress for a later session. Resume from the saved handover when a fresh or resumed project session needs prior context.
---

# Project closeout

Apply the closeout phrase case-insensitively and allow straight apostrophes, curly apostrophes, no apostrophe, and trailing punctuation. Apply it when the user is ending project work.

## Save and pause

1. Identify the active project root from the workspace, its project instructions, or Git. If work was in a subfolder, save at the project root.
2. Read any existing `handover.md` first. Confirm the current files and, if available, Git status. Use the work already done in the current chat and existing verification results.
3. Create or update `handover.md` at that root. Capture the goal, completed changes with file paths, work in progress, what was verified and where, known blockers, user preferences that affect the project, and the first concrete next step. Preserve useful earlier decisions and add a dated history entry. Record the status observed at closeout.
4. Keep secrets and unnecessary personal information out of the handover. Point to configuration locations without storing values.
5. Maintain a short pointer from the project's `AGENTS.md` so a fresh session reads the handover first. Use the user's saved closeout preference in their global Codex instructions. If a supported memory-write capability is available, save the preference and a pointer to the handover there. Keep the project snapshot in the project folder.
6. Confirm the saved path and whether any work remains. Pause project work at that point.

## Resume

Read the project's `handover.md` before reconstructing status from the previous chat. Check the files relevant to the next task and reconcile stale notes with the working tree. Follow the user's latest request, using the recorded next step when they ask to continue.
