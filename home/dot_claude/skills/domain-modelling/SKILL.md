---
name: domain-modelling
description: Grill the user about the domain of a new problem, or audit the domain model of an existing codebase, and produce a domain model (glossary, events, lifecycles, invariants, boundaries, outside systems, failure rules, and the types they imply). Use when the user wants to model a domain, design the data model of a new project, or says "domain model", "model this problem", or "grill me on the domain".
---

# Domain modelling

Build a shared model of the problem before anyone picks tables, classes, or files. The model is the user's knowledge, written down so a coder can read it. Your job is to ask the questions that pull it out, in an order where each answer makes the next question concrete.

## Ask in rounds

Work in rounds. Each round asks only questions whose prerequisites are settled. Wait for the answers before the next round.

- Ask with a question tool when one exists (such as **AskUserQuestion**). Otherwise number the questions in prose.
- Give each question 2 to 4 concrete choices, your recommended choice first, with what each choice costs and what it rules out.
- Ground every question in an example. "When a parcel arrives damaged, who finds out first?" beats "What are the failure modes?"
- Look facts up yourself when you have tools. The decisions are the user's.
- When an answer contradicts an earlier one, say so and settle it before you move on.

## Work the stages in order

Each stage feeds the next. Skip a stage only when the problem has nothing for it, and say that you skipped it.

1. **Purpose and actors.** Who uses the system, what they ask it to do (commands), and what they get back. Name what the system is not responsible for.
2. **One scenario end to end.** Walk one real example from the first trigger to the last effect. Then walk one where something goes wrong.
3. **Events.** List what happens, in the past tense and in time order: "order placed", "payment failed". Events are easier to agree on than nouns.
4. **Vocabulary.** Write a glossary from the words in stages 1 to 3. One word, one meaning. Flag every clash: one word for two things, or two words for one thing.
5. **Things and identity.** Which things are tracked over time (entities), and what identifies each one. Which things are only values, where two equal values are the same value.
6. **Lifecycles.** For each entity, its states and the events that move it between them. Ask which combinations must never happen. Those are the invalid states the types must rule out.
7. **Rules that always hold.** List the invariants. For each one, name the writes that must land together and the one place that owns the rule.
8. **Source of truth.** For each fact, who owns it, who only reads it, and whether it is stored or derived.
9. **Boundaries.** Group the model by body of knowledge, not by execution order (load, validate, save). Where one word means different things in two groups, that line is a boundary.
10. **The outside world.** For each external system (APIs, sites, devices, people), what it sends, what it gets wrong, and the translation layer that turns its shape into the model's words.
11. **Time and failure.** Clocks and time zones, ordering, duplicates, retries, partial runs. Ask what happens when each step runs twice or stops halfway.
12. **Shape.** Only now, the code shape the model implies: typed values for identifiers and units, unions or lookup tables in place of branching on a kind, typed events from end to end, and the volumes and read patterns that pick the storage.

## Audit an existing codebase

When the user points at a codebase, build the model from the code first, then grill on the gaps.

1. Read the code for each stage and fill the model with what it shows, citing files.
2. For each stage, report where the code disagrees with itself: names that clash, states the types allow but the domain forbids, rules enforced in two places or none, outside shapes that leak past the translation layer.
3. Ask the user only about the gaps the code cannot answer.
4. Propose changes only when they delete branches or invalid states. Reject a change that adds a layer and deletes nothing. Name every data migration a change needs.

## Write the model

Stop when every stage is settled or marked skipped, and the user confirms the model. Then write it as one document with these sections: Purpose, Glossary, Events, Entities and lifecycles (a state table each), Invariants (with owner), Boundaries, Outside systems, Time and failure, Shape, Open questions.

In a repository, write it to `docs/domain-model.md` unless the project already keeps a glossary or ADRs, then extend those. In a chat, give it as a document the user can keep.
