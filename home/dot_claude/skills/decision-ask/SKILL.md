---
name: decision-ask
description: "Write a decision ask: the brief you send when the user must choose in the middle of work, so they can decide from that one message. Use before you ask the user to pick at a stop, an escalation, a trade-off or a rework cap, and when the user says they are lost on a decision or asks for a recap of one. Not for grilling questions."
---

# Decision ask

The user often answers from the phone, between projects, with none of this session in mind. Three short options with no context leave them lost. Send them the whole decision in one message.

Skip the ask for grilling questions, where the user usually knows what they want. Skip it too for a report where every check passed and you only ask to go on: say that in a few lines.

## Send this shape

Send the ask as your message text, then end your turn. Do not put it in a question tool such as AskUserQuestion. The dialog can hide the text before it.

```
<project> · <what>: <the question>?
While you decide: <what waits, and what keeps running>.

## Where the work stands
<The goal in the user's words. Each task or issue: done, stuck, or left.>

## The problem
<What a user of the product would see, then the mechanism in one line.>
<You decided: "the user's words", or The spec says: "...", or I added: "a rule that you or an agent wrote">

## What we tried
1. <What attempt 1 tried. What it found.>

## Options
A. <As it is, when the work can stay as it is.>
   Next: <the action this answer starts, such as "I commit the fix and start issue #4">.
   Costs you: <in the user's terms: a day of a stale site, a manual step, money, another round>.
   Undo: <easy or hard, and how>.
B. <...>

## My pick
<Letter>. <Why.>
Would change my mind: <...>.

## Reply with
A or B, or your own words.
```

## Fill it in

- End the first line with the question. A phone notification shows only that line.
- Mark whose rule is at stake. A rule marked `I added:` is the user's to drop. In one factory run, such a rule caused two of the three rework rounds.
- Give every attempt and spike a numbered line with what it found, failed ones too.
- Give two to four options. Each `Next:` names a concrete action. "Keep it as evidence" starts nothing, so it is not an option.
- Put your pick after the options, so the user weighs them before your view.
- Call agents by their role, such as "the reviewer", and files by what they hold. Agent names and internal paths mean nothing on a phone.
- Stay under about 450 words. Cut each line that does not help the user choose.
- If other messages bury the ask before the user answers, send it again.
- If the ask does not land, re-pitch it as `wait-what` says.

In a factory run, `round.ts ask` writes and checks this shape. Use it there.
