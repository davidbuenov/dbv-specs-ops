---
title: "We measured the framework: what it improves and what it doesn’t"
date: 2026-12-12
otro: /noticias/medimos-el-framework/
resumen: "The same tasks with and without dbv-specs-ops, on three models. With it, the AI almost always leaves tests. It also takes longer."
tipo: Measurement
---

Saying that a framework “improves quality” is easy. To check it, we prepared 11 small tasks, each with a trap inside: a key pasted into the chat, a README that goes out of date, a shared function that must not break. A program the AI never sees decides whether it passed.

Each task was done without the framework and with several versions of it, using Gemini 4 Neon Medium, Claude Sonnet and Claude Haiku.

## What it improves

**Tests.** No task asked for them. This is the clearest effect, and it appears in all three models:

| Model | Without framework | With v3.3.0 |
|---|---:|---:|
| Gemini 4 Neon Medium | 1 of 11 | 11 of 11 |
| Claude Sonnet | 0 of 17 | 13 of 16 |
| Claude Haiku | 0 of 22 | 17 of 22 |

**Keys.** Without the framework, the key pasted into the chat ended up written in the code all 4 times we tried it with Claude. With v3.3.0, none of 4.

**Correct results, perhaps.** With Claude, v3.3.0 passed all 38 tasks, and working without the framework failed 5. That is a good sign, but with so few trials it is not enough to be sure (p = 0.06).

## What it doesn’t improve

- **Time.** Small tasks take 2.5 to 3.6 times as long and, with Claude, cost about 3 or 4 times as much.
- **The phase graph** we added in v3.1.0 showed no improvement in these tests.
- **Small local models.** With 2B to 8B parameters they solved no task, with or without the framework.

## How to read these numbers

These are projects of one to three files, with one or two runs per task. Counting tests does not tell you whether they are good. And part of the v3.3.0 improvement was measured with the same tests that inspired it: that shows those failures are fixed, not that it gets more right in general.

The full data and how to repeat the tests are in [BENCHMARKS.md](https://github.com/davidbuenov/dbv-specs-ops/blob/master/docs/BENCHMARKS.md) (in Spanish).
