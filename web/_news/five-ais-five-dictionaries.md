---
title: "Five AIs, five dictionaries"
date: 2026-12-28
otro: /noticias/cinco-ias-cinco-diccionarios/
resumen: "We compared the commands of Claude Code, Antigravity, Codex, Grok Build and Copilot. They do similar things under different names, and sometimes the other way round."
tipo: Comparison
---

Almost every coding assistant can plan, review code or keep working until a task is done. But each one has its own name for it, and sometimes the same name does different things.

| To… | Claude Code | Antigravity | Codex | Grok Build | Copilot |
|---|---|---|---|---|---|
| Plan | `/plan` | `/plan` | `/plan` | `/plan` | `/plan` |
| Work until done | `/goal` | `/goal` | `/goal` | `/goal` | `/autopilot` |
| Test | `/verify` | `/browser` | — | Debug mode | `/tests` |
| Review | `/code-review` | `/diff` | `/review` | `/agent-review` | `/review` |
| Deliver | `/ship` | — | — | `/split-to-prs` | `/pr` |
| Remember | `/memory` | `/learn` | `/memories` | `/remember` | `/chronicle` |

This is the closest equivalent in each case. Grok Build is the former Cursor.

**A false friend:** in Copilot, `/autopilot` works on a task until it is finished. In Grok Build, it watches a pull request.

## The best of each one

- **Codex** treats a goal as unproven until every requirement has its evidence.
- **Antigravity** warns about something tests cannot see: that someone has weakened the tests themselves.
- **Claude Code** starts the application and looks at the result, instead of settling for the tests.
- **Grok Build**, when debugging, proposes several hypotheses and checks them against data before touching anything.
- **Copilot** asks for a second opinion on the plan, from another model by default.

## What they all lack

In what we studied, none of them keeps numbered requirements, follows them through to their test and remembers the paths already ruled out. That is the part dbv-specs-ops covers, and you ask for its phases the same way in all of them: “plan phase”, “test phase”…

## What we looked at

The official documentation of all five and, for Codex, its open source code too, in December 2026. We did not run the commands to compare results. An assistant using a technique does not prove that it works better: that is why we measure the ones we adopt.
