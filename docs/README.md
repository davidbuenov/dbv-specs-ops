# Project Documentation / Documentación del Proyecto

This directory contains the operational documents that guide AI-assisted development.
Este directorio contiene los documentos operativos que guían el desarrollo asistido por IA.

| File | Role | When to use |
|---|---|---|
| [`MASTER_PROMPT.md`](./MASTER_PROMPT.md) | Shared rules, boundaries and phase index | Loaded by the activation files. In a web chat, attach the output of `pg-guide.py --bundle` instead |
| [`phases/`](./phases/) | Instructions for each phase: `spec`, `plan`, `build`, `test`, `code-simplify`, `ship`, `maintain` | The AI reads the file of the phase it enters |
| [`BOOTSTRAP.md`](./BOOTSTRAP.md) | Initial configuration of a project | Once, while `project.config.md` still has placeholders |
| [`CODING_STANDARDS.md`](./CODING_STANDARDS.md) | Mandatory coding standards | In build and code-simplify |
| [`SPECIFICATIONS.md`](./SPECIFICATIONS.md) | Requirements, users and acceptance criteria | Fill in during **Phase 0 (Spec)** before planning |
| [`ARCHITECTURE.md`](./ARCHITECTURE.md) | Stack, directory structure and technical decisions | Fill in after Phase 0, before **Phase 1 (Plan)** |
| [`DESIGN.md`](./DESIGN.md) | Visual design system: color tokens, typography and UI components | Fill in during **Phase 0 (Spec)** if the project has a UI. Optional otherwise. |
| [`WEB_TO_DESKTOP_MIGRATION.md`](./WEB_TO_DESKTOP_MIGRATION.md) | Strategic decisions for turning an **existing web app** into a native desktop app | Consult **before** `NATIVE_DESKTOP_APPS.md` whenever the code already exists as a web app |
| [`NATIVE_DESKTOP_APPS.md`](./NATIVE_DESKTOP_APPS.md) | Desktop app architecture (Tauri v2) & 8 design lessons | Fill in/consult only if the project is a compiled native desktop app |
| [`AI_DESKTOP_ARCHITECTURE.md`](./AI_DESKTOP_ARCHITECTURE.md) | Hybrid AI assistant integration (Local, Cloud & ACP Agents) | Consult when embedding AI assistants or agent tools in native apps |
| [`NATIVE_APPS_RELEASE_CI.md`](./NATIVE_APPS_RELEASE_CI.md) | Cross-platform GitHub Actions CI/CD for native desktop binaries | Consult when setting up CI/CD for compiled multi-platform desktop apps |
| [`MARKETPLACE_PUBLISHING.md`](./MARKETPLACE_PUBLISHING.md) | App marketplace submission guide & checklist (Microsoft Store, Uptodown, etc.) | Consult before distributing compiled desktop apps to marketplaces |
| [`templates/`](./templates/) | AI specification catalog (`AI_SPECIFICATIONS.template.md`), bilingual end-user AI help (`IA.template.md`, `IA.en.template.md`) and clean `task.template.md` / `memory.template.md` | Used by `/dbv-spec`, `/dbv-ship` and the bootstrap (when `task.md`/`memory.md` still hold the framework's own history) |
| [`ADOPTION_PROMPT.md`](./ADOPTION_PROMPT.md) | Onboarding SDD onto an existing project | Use instead of Phase 0 if you already have code but no SDD docs |
| [`UPGRADE_PROMPT.md`](./UPGRADE_PROMPT.md) | Upgrading an existing SDD project to the latest framework version | Download this single file and tell your AI: *"Read docs/UPGRADE_PROMPT.md and upgrade my project"* |
| [`REVIEW.md`](./REVIEW.md) | Review passes and severities (Bugs / Security / Compliance) | Used by `/dbv-code-simplify` — Critical findings block `/dbv-ship` |
| [`GUARDRAILS.md`](./GUARDRAILS.md) | Deterministic guardrails (git/CI) backing up advisory prompt rules | Optional — consult when a rule must be near-impossible to skip |
| [`PARALLEL_WORK.md`](./PARALLEL_WORK.md) | `git worktree` mechanics for Orchestrator Mode | Consult when running 2-3 independent AI sessions in parallel |
| [`PLATFORMS.md`](./PLATFORMS.md) | Portability contract: one source of truth, thin adapters per assistant (commands, per-phase skills), the switch test | Consult when adopting a new assistant (Antigravity, Codex...) or before changing the framework |
| [`FRESHNESS.md`](./FRESHNESS.md) | Currency gate: verify new dependencies and APIs against current docs, target versions, deprecation warnings as errors | Consult in `/dbv-plan` and `/dbv-test`, or when the AI uses a library you do not know |
| [`SECURITY.md`](./SECURITY.md) | Security gate: OWASP Top 10, OWASP LLM Top 10 and CWE as the shared vocabulary, finding format, and rules for project-declared scanners | Consult in `/dbv-plan` (risks) and `/dbv-code-simplify` (Security pass) |
| [`ACCESSIBILITY.md`](./ACCESSIBILITY.md) | Accessibility gate: WCAG 2.2 AA, automated and manual checks, and what may be claimed in public | Mandatory in `/dbv-test` and `/dbv-ship` if the project has an interface |
| [`subtasks/planificador.md`](./subtasks/planificador.md), [`subtasks/verificador.md`](./subtasks/verificador.md) | Portable roles: read-only planner and evidence-only verifier | Optional — `/dbv-plan` and `/dbv-test` (see `PARALLEL_WORK.md`, «Roles de agente y traspaso») |
| [`subtasks/revisor.md`](./subtasks/revisor.md) | Read-only independent reviewer role (portable template) | Optional — with `scripts/review-packet.py` for a clean-context review (`project.config.md`: `Revisión independiente`) |
| [`SOURCE_OF_TRUTH.md`](./SOURCE_OF_TRUTH.md) | Coexistence with Jira/ServiceNow/etc. | Optional — only if the project already tracks work externally |
| [`METRICS.md`](./METRICS.md) | Leading/lagging indicators per phase | Optional — read from git history alone |
| [`MAINTAIN.md`](./MAINTAIN.md) | Optional Phase 7 — autonomous loop closure | Enable via `project.config.md` if the project has CI/monitoring to watch |
| [`PROCEDURAL_GRAPHS.md`](./PROCEDURAL_GRAPHS.md) | Phase graph and Rejection Memory: what was taken from *Procedural Graphs* (arXiv:2609.09153) and why | Read before changing the phase graph or when a rejected approach comes up |
| [`PROCEDURAL_GRAPH.json`](./PROCEDURAL_GRAPH.json) | The SDD cycle as transitions with `condition` / `guidance` / `pitfalls` — single source of the phase blocks and the shortcuts | Edit, then `scripts/pg-guide.py --validate` and `--write-commands` |

## Document Flow / Flujo entre documentos

```
MASTER_PROMPT          →  defines HOW the AI works (shared rules + index)
phases/*.md            →  defines each phase, read on entering it
SPECIFICATIONS         →  defines WHAT we build and WHY
ARCHITECTURE           →  defines WITH WHAT and HOW we build it
DESIGN                 →  defines HOW IT LOOKS (UI projects only)
WEB_TO_DESKTOP_MIGR.   →  defines WHETHER and HOW to migrate (existing web apps only)
NATIVE_DESKTOP_APPS    →  defines Desktop Architecture (Tauri/native apps only)
AI_DESKTOP_ARCHITECTURE → defines Hybrid AI Integration (Desktop AI Assistants & ACP)
NATIVE_APPS_RELEASE_CI →  defines Multi-platform CI (compiled desktop apps only)
MARKETPLACE_PUBLISHING →  defines Store Checklist (store distributed desktop apps only)
REVIEW                 →  defines Review Passes & Severities (used by /dbv-code-simplify)
GUARDRAILS             →  defines Deterministic Enforcement (optional, git/CI layer)
PARALLEL_WORK          →  defines Parallel Sessions (git worktree, Orchestrator Mode)
SOURCE_OF_TRUTH        →  defines Who Owns State (optional, external ticket systems)
METRICS                →  defines Per-Phase Indicators (optional)
MAINTAIN               →  defines Autonomous Loop Closure (optional Phase 7)
PROCEDURAL_GRAPH.json  →  defines the Phase Gates (condition/guidance/pitfalls) injected into each phase command
scripts/pg-guide.py    →  validates the phase graph, prints a phase's 2-hop context and regenerates the command blocks
scripts/release-notes.py →  turns a CHANGELOG section into a GitHub Release (English first, Spanish below); used by /dbv-ship
PLATFORMS              →  defines the Portability Contract (one source of truth, thin adapters, switch test)
scripts/pg-guide.py --write →  regenerates the phase blocks and the shortcuts (.claude/commands/, .agents/skills/) from the graph
scripts/dep-audit.py    →  checks manifests: unpinned versions, drift from target versions, and (--online) outdated or non-existent packages
scripts/test-audit.py   →  honest tests: which tests and rules were deleted, skipped or relaxed; --prove checks that new tests fail against the previous code
scripts/doc-audit.py    →  checks documentation: broken relative links, public functions without docstring, code changed without docs
scripts/review-packet.py →  builds a self-contained review packet for a clean-context reviewer (any assistant); --plan asks for a second opinion on a plan
scripts/run-evals.py   →  portable evals runner (no bash/jq): same suite against any assistant's CLI via AI_CLI
scripts/trap-evals.py  →  trap evals (evals/traps/): measures whether the framework improves the outcome, with and without it
scripts/guard.py       →  optional PreToolUse hook (Claude Code and Antigravity): denies linter-config edits, --no-verify and secrets
scripts/orchestrate.py →  optional multi-session orchestration: git worktrees, scope contract and scope check
scripts/agent-audit.py →  checks that every activation file points to MASTER_PROMPT.md and has no hidden characters or pasted secrets
scripts/dbv-lint.py    →  checks the rules deterministically (single-return AST rule, plan frontmatter, @spec traceability, phase graph)
memory.md (root)       →  includes the Rejection Memory: discarded approaches the AI checks before proposing
task.md (root)         →  records state and ensures continuity between sessions

ADOPTION_PROMPT        →  used once, to adopt SDD on a project that has no SDD docs
UPGRADE_PROMPT         →  used when upgrading the framework to a new version
```

The AI must read these files at the start of each session before writing a single line of code.
La IA debe leer estos archivos al inicio de cada sesión antes de escribir una sola línea de código.
