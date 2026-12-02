---
name: feature-plan
description: Write a feature plan as a Lavish artifact that follows the portfolio plan standard — size gate, problem, ground truth, system architecture, program design, vertical slices, verification, risks, assumptions register, decisions, review contract — so nothing is assumed at build or discovered at review. Use when asked to plan, design, spec or scope a feature, change, migration or spike in any nmp-ai-portfolio project, before any code is written. Use with the lavish skill.
---

# feature-plan

A plan is the alignment artifact the review is checked against. Agents are trained to make tests
pass, not to keep a codebase maintainable, so design is decided by a human in the plan, not
discovered in the PR. Source and rationale: `nmp-central-ai/.lavish/s09_plan-structure-from-harness-talk.html`
(Dex Horthy, "AI Writes the Code Now. So Why Is Everything Falling Apart?", AIE 2026).

The four layers from the talk — **product → system architecture → program design → vertical
slices** — expand into eleven fixed sections. Every plan has all eleven, in this order. A section
that does not apply says `n/a — because …` in one line; it is never deleted.

## Step 0 · Size gate (decide before writing anything)

A full plan is required if **any** is true:

- more than one module changes
- a schema, data model, Chroma metadata key or file format changes
- a public contract changes (API route, CLI flag, event, env var)
- a new dependency or platform service (`PLATFORM.md`) is added
- anything a user sees changes
- the work spans more than one repo

None true → do not write a plan. Give the agent a short brief in chat (goal · files · done-when)
and stop. Criteria only; never size or time estimates.

## Workflow (with lavish)

1. **Read first.** The project's `AGENTS.md` and `readme.md`; `nmp-central-ai/PLATFORM.md` if
   tracking, DB, gateway or deploy is involved; the code paths the feature touches.
2. **Open the playbooks** the plan needs: `npx -y lavish-axi playbook plan` always, plus `input`
   (decisions), `diagram` (any flow — use Mermaid), `comparison`, `code` as relevant.
3. **Create the artifact.** `ls .lavish/` in the project being planned, take the next `sNN_`, and
   copy `template.html` (beside this file) to `.lavish/sNN_<feature>-plan.html`. It links
   `house.css` + `project.css`; if the project has no `.lavish/house.css`, run
   `make -C ~/git/nmp-ai-portfolio/nmp-central-ai install-house-ui` first. Follow the
   platform-ui rules: no token blocks, no raw hex.
4. **Fill every section** per the contract below. Replace every `TODO:` marker.
5. **Check it:** `uv run python <this skill>/check_plan.py .lavish/sNN_<feature>-plan.html`.
   It fails on a missing or out-of-order section, a leftover `TODO:`, an empty assumptions
   register, or a slice without hypothesis/review path/gate. Fix, re-run, until it passes.
6. **Review loop.** `npx -y lavish-axi <file>`, then `npx -y lavish-axi poll <file>` (tracked
   background task if the harness limits foreground time). Fix `layout_warnings` first.
7. **Fold answers in.** Each answered decision becomes `D<n>` in §09's resolved list *and* is
   written into the sections it changes; remove it from the open questions. Assumptions the user
   confirms move to `verified`. Re-run the checker, then `--agent-reply`.
8. **Ready** only when `check_plan.py <file> --ready` passes and the definition of ready holds. Say which items fail rather than
   claiming ready.

## Section contract

| § | Section | Must contain | Prevents at build → at review |
|---|---|---|---|
| 00 | Size gate | which criteria triggered the plan | over/under-planning |
| 01 | Problem & desired behaviour | who, problem in one line, current vs desired side by side, **non-goals**, house-UI mockup if user-visible | "I assumed it also did X" → "that's not what I meant" |
| 02 | Ground truth | current state; every claim cites `file:line`, command output or doc | "I thought that existed" → duplicated code |
| 03 | System architecture | components and what each owns; **contracts as exact shapes** (routes, payloads, CLI flags, files); data model; constraints (platform services, one-process-per-store, secrets, cost) | invented payloads → contracts disagree |
| 04 | Program design | file layout (each file + what it owns); **typed signatures of every new public function/class**; **call stack of the main path** entry → storage; boundaries (what must not be imported/reached) | agent picks module boundaries → shotgun surgery, needless try/catch, misplaced logic |
| 05 | Vertical slices | per slice: **hypothesis**, exact **review path** (URL/command where the effect is visible), **gate** (deterministic checks before judge checks), repos touched. Vertical only, never horizontal layers; a slice whose hypothesis cannot be seen fails review | "wire the UI at the end" → one huge invisible PR |
| 06 | Verification | per slice: test files to add, eval/metric, fixtures, what is mocked (LLM, embeddings, network), what "done" means checkably | "tests pass = done" → tests bent to pass |
| 07 | Risks, migration, rollback | each risk + what covers it; data migration, backwards compatibility, rollback — each filled or "none, because …" | "existing data is fine" → broken store |
| 08 | Assumptions register | every assumption with status `verified` (evidence) / `verify in V<n>` / `→ D<n>`. **The build may rely on nothing not listed here** | silent guesses → "why did you assume that?" |
| 09 | Decisions | open: options, trade-offs, recommendation, as lavish `input` forms; resolved: `D<n>` one-liners | agent picks a side → "we never agreed to that" |
| 10 | Review contract | PR is reviewed against §03–§06 + decisions; each PR names its slice and lists **deviations from plan** with reasons; a deviation updates §04/§05 before merge | unreported drift → review is "yep, as discussed" |

## Definition of ready

- §00–§10 present, in order, each filled or `n/a — because …`
- no `TODO:` left; checker passes
- every §08 row is `verified` or names the slice that verifies it; nothing points at an open decision
- §09 has no open decisions
- every slice in §05 has a review path the user can open

## PR block (§10, paste into the PR description)

```markdown
## Plan
- Plan: <project>/.lavish/sNN_<feature>-plan.html
- Slice: V<n> — <hypothesis>
- Review path: <url or command>

## Deviations from plan
- none   (or: <what changed> — <why> — plan §<n> updated)
```

## Rules

- Never skip a section; never reorder; never merge two into one.
- Verify before stating: a §02/§03 claim without evidence goes into §08 as an assumption instead.
- Do not put a resolved question in the open list (lavish plan pitfall).
- Do not restyle or retrofit older plans; they are dated receipts (D30). The standard applies to new plans.
- Keep it in the project being planned (`<project>/.lavish/`), not in nmp-central-ai, unless the
  feature is a platform change.
