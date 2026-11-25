---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round, then wait for the user's answers before the next round.

Ask each round with the **AskUserQuestion** tool, never as a prose list of questions:

- One question per frontier decision, up to 4 per call. If the frontier is larger, ask the most load-bearing 4 first; the rest go in the next call of the same round.
- Each question offers 2–4 concrete choices. Put your recommended choice first and append "(Recommended)" to its label.
- Each choice's description gives its pros and cons in plain language (what it costs, what it buys, what it rules out), not jargon.
- Use `preview` when the choices are concrete artifacts worth comparing side by side (interface sketches, code shapes, layouts).
- The user can always pick "Other" for a free-text answer; treat that as a decision that may reshape the tree.

If a question needs context too long for the question text, give it in a short message just before the tool call.

Each round the user answers reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), dispatch a sub-agent with a fresh context window to find it; don't ask the user for anything you could look up yourself. Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait for the sub-agent to report; ask the rest of the frontier now. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
