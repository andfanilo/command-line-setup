---
name: principle-guard-the-context-window
description: "Apply to long or multi-session work, before a restart or compaction, when reading bulk material (transcripts, logs, large sweeps), and when handing work to a subagent. Keep the working state in files and the main thread small."
---

# Guard the Context Window

A session's context is working memory, not storage. It fills, compacts, and ends. Anything the next session or the next agent needs must live in a file.

**Why:** A full context reasons worse, and compaction keeps a summary you didn't write. Work that exists only in context is lost at the restart.

- **Pause into a file.** Before a restart, a checkpoint, or likely compaction, write a handoff the next session reads first: the goal, what is done and verified, the current state, the next action, and any decision waiting on the user. Point at existing logs instead of copying them.
- **Restart at a boundary.** End a session after a verified unit or a phase, not in the middle of a step. A fresh session that starts from the handoff beats a full one that carries on.
- **Send bulk reading to a subagent.** Transcripts, long logs, and wide searches go to a subagent that returns a summary with file paths. Keep the summary in the main thread, not the raw output.
- **Brief fresh agents with full scope.** Give new work, a fix round, or a retry to a fresh agent with the original brief, every later directive, and the previous agent's report. Reuse an agent only for state that is expensive to move, such as an uncommitted checkout or a running process.
- **Reconcile on resume.** If the handoff is not the last thing written, the session ended unexpectedly. Check the real state (files, git, running processes) before acting on the handoff. See the **principle-make-operations-idempotent** skill.

You skipped this when a restart loses a decision, when a subagent asks for context its brief should have carried, or when the main thread holds a log you could have summarized.
