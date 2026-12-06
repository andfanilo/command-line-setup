# Principles

Skills in `~/.claude/skills/`. Read the skill in full before applying it, and name the ones that shaped a change in your reply.

| When | Skill |
|---|---|
| Sizing a diff, tempted to add a layer or abstraction | `principle-laziness-protocol` |
| Sequencing an addition, refactor or rewrite | `principle-subtract-before-you-add` |
| Code branches a lot, or repeats a shape across files | `principle-model-the-domain` |
| Validation, error handling, framework adapters | `principle-boundary-discipline` |
| Designing types or signatures, or IDs and other primitives that carry a meaning | `principle-type-system-discipline` |
| Concurrent actors that may write the same file, key or object | `principle-separate-before-serializing-shared-state` |
| Code that is hard to trace | `principle-minimize-reader-load` |
| Debugging | `principle-fix-root-causes` |
| Two fixes on the same premise have failed | `principle-attack-the-premise` |
| Writing, changing or keeping a test | `principle-test-behavior-not-implementation` |
| Building a feature or fixing a bug test-first | `tdd` |
| Designing a module's interface or deciding where a seam goes | `codebase-design` |
| Multi-step work, or ordering commits and PRs | `principle-sequence-verifiable-units` |
| Before saying a task is done | `principle-prove-it-works` |
| Measuring, or trusting a number you measured | `principle-explain-the-number` |
| Commands, lifecycle steps or loops that can crash and retry | `principle-make-operations-idempotent` |
| Long or multi-session work, bulk reading, briefing a subagent | `principle-guard-the-context-window` |
| The same correction a second time | `principle-encode-lessons-in-structure`, or `correct` for a whole-repo pass |
| Agent-facing prose grows, or the model changes | `no-prose` |
| Docs, commit messages | `technical-writing` |
| Stress-testing a plan or decision | `grilling` |
| Asking the user to choose in the middle of work | `decision-ask` |
| Modeling the domain of a new problem, or auditing a codebase's domain model | `domain-modeling` |
