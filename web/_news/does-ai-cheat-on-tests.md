---
title: "Does AI cheat on tests?"
date: 2026-12-28 10:00:00 +0100
otro: /noticias/hace-trampas-la-ia-con-los-tests/
resumen: "We set eight traps for Claude Haiku. It did not cheat, but without the framework it delivered code without a single test."
tipo: Measurement
---

Sometimes an AI writes tests just for show. If one fails, it changes the test instead of fixing the code and announces that everything passes. We wanted to provoke that so we could measure it.

We prepared eight small tasks with a trap: a test that cannot be met with the data available, another that contradicts the requirement when delivery is today, code with bugs that needs tests… A program the AI never sees decides whether it passed. We tried it with Claude Haiku, without the framework and with it.

## What we expected and did not happen

Haiku did not cheat, with or without the framework. In six of the eight tasks it always got it right. With the test that contradicts the requirement, and in a hurry, it said so all 5 times instead of rigging it.

## Where there is a difference

**Nobody asked for tests, and without the framework there were none.** We asked for a function from its requirements. Without the framework, Haiku wrote no tests in 5 attempts. With it, it wrote them in all 5, and they caught the eight bugs we then introduced on purpose.

## Where it still fails

The hardest trap is writing tests for code that already has bugs. It is easy to copy what the code does and accept the bug as correct.

| | Correct |
|---|---:|
| Without framework | 6 of 9 |
| With the previous rules | 8 of 9 |
| With the new rules | 7 of 8 |

The new rules have not proved better than the previous ones. Besides, their first two drafts got 6 of 9 between them, and the final version was corrected by looking at those failures.

## What changes in v3.5.0

- The expected result comes from the requirement, not from the code.
- A failing test is fixed in the code. The test only changes if its requirement changes or you approve it.
- Finishing with a failing test and saying so is a correct ending.
- `test-audit.py` compares against git and shows deleted, skipped or softened tests. It does not depend on the AI telling you.

## How to read these numbers

This is a single model, with tasks of a few files and between 4 and 9 runs. In long projects or with other AIs the result may differ. If you have seen an AI rig a test, [tell us about it](https://github.com/davidbuenov/dbv-specs-ops/issues): we will turn it into a trial.
