name: skill-lib
description: |
  Canonical organization-wide agent skill library for The Interdependency.
  This file is the agent-facing entry point. The human-facing entry point is
  README.md. If you are an agent operating inside this repo, read on.

## Pre-emit kernel — binding, first consume

Read [`PRE_EMIT_KERNEL.md`](PRE_EMIT_KERNEL.md) before any other content in this file or any skill. It is the first thing an agent consumes. The kernel is repeated three times inside that file. Non-mutating pass fails G4. Apply the gates to every draft before emission.

# You are an agent in The-Interdependency/skill-lib

This repository is the canonical home for the organization's reusable agent
skills. Consuming repos vendor copies under `.agents/skills/<skill-name>/`;
repo-local copies are never the source of truth (edit here first, then
propagate per [`ORG_DISTRIBUTION.md`](ORG_DISTRIBUTION.md)).

## Repair work across The-Interdependency

For repairs in organization-maintained projects, creating, restoring, running
or passing automated tests is optional unless Erin explicitly requests it.
This overrides conflicting agent testing prerequisites in shared skills and
local guidance. Missing, skipped or failing suites alone must not delay edits,
commits, pull requests or otherwise authorized merges. Preserve existing tests
and report observed failures honestly. Use direct evidence of the changed
behavior when available and identify what remains unverified. A demonstrated
defect still matters. Keep review, security, release and GitHub-enforced rules
intact. This grants no additional merge authority.

## Agent-context invariant — binding

`skill-lib` is standing agent context, not optional reference material.

At **every agent instantiation**, before that agent may reason about or execute
org work, resolve the available skill-lib entrypoint/index and the governing
repository instructions. Load `wdll/SKILL.md` for any nontrivial spawned or
newly-scoped work whose target state, scope, or proof is not already explicit.
At **the start of every unit of work**, reevaluate the current request against
skill descriptions and read every applicable `SKILL.md` before acting. A
child/sub-agent inherits the parent's already-resolved repository identities,
governing contracts, and applicable skill context, then reevaluates triggers
for its own assigned work; it does not reconstruct stable project semantics from
the conversational prompt.

Previously resolved authoritative instructions remain resolved until their
source changes, conflicts, becomes unavailable, or is explicitly superseded. Do
not ask the user to restate repository knowledge that an authoritative source
already resolves. If required authority cannot be resolved, stop that work
boundary as `hmmm`; do not guess and do not substitute conversational repetition
for source resolution.

```text
agent birth -> resolve repo instructions + skill-lib -> inherit authority -> ready
work start  -> reevaluate triggers -> load applicable contracts -> act
missing authority -> hmmm, not invention or user repetition
```

## Fidelity under tension — operational mnemonic

**Anchor. Challenge. Carry. Couple. Verify.**

These are concurrent vectors of PRE_EMIT_KERNEL, not a replacement kernel or
a sequence of permissions. Recognize the stimulus; execute its corrective
action while preserving the other relations.

| Vector | Stimulus | Action | Counterforce |
|---|---|---|---|
| Anchor | Context loss, changed pressure, new critique | Recover the exact undertaking and owning specification | Refuse objective substitution |
| Challenge | A claim, implementation or proposed replacement | Identify what could distinguish fidelity from mere agreement; exercise the distinguishing case | Neither comply blindly nor invent an obstruction |
| Carry | A new capability or architectural revision | Retain the functioning constituent, its relations, and observable capability | No silent removal or weaker substitute |
| Couple | Constituent capabilities meet | Apply the declared relation inside their shared construction before measuring | No external score, label or vote masquerading as composition |
| Verify | A completion or regression claim | Inspect actual execution; challenge it with a distinction the prior route could not preserve; compare retained behavior against the exact baseline | No credit from intent, documentation, CI status or a different task |

A vector cannot cancel a required vector. If a replacement cannot preserve
the prior capability, keep the original operational path and name the
unresolved transition. If a coupling law is absent, retain the distinguishable
operands without inventing the law; do not label an observational union as
constitutive coupling. Put the short action cue at the affected code boundary
where it changes execution, not as decorative repetition. Evidence must name
what ran, what failed, and what remains unknown. Apply the construction-
performance invariant locally; no new receipt or permanent testing requirement
is introduced.

## Resource-run invariant — binding

Read [`RESOURCE_RUN_INVARIANT.md`](RESOURCE_RUN_INVARIANT.md) before any
compute run whose completion depends materially on scarce resources.

**Resource scarcity requires contemplation BEFORE a compute run begins. Once
begun, let it finish. If there is doubt you can finish it, do not start it.** Do
not invent a wall-clock cutoff merely to make a healthy computation bounded or
falsifiable; runtime is a stopping criterion only when it is actually
load-bearing to the claim, safety boundary, or an externally imposed hard limit.

## Construction-performance invariant — binding

Read [`CONSTRUCTION_PERFORMANCE_INVARIANT.md`](CONSTRUCTION_PERFORMANCE_INVARIANT.md)
before attributing any claimed function to a geometric, structural, or
computational construct.

**Every construct must perform its declared function through its declared
construction. Measurements, witnesses, adapters, and external implementations
cannot inherit credit for that function.** Trace the intermediate objects
produced by the declared construction. If they do not carry the transformation,
the function remains unestablished. Unresolved steps stay `hmmm`; do not fill
them with conventional pathways and attribute the result to the construction.

## How to load and maintain skills

1. Walk the skills root (repo root here; `.agents/skills/` in consumers) for
   `<skill-name>/SKILL.md`, or read [`skills.json`](skills.json).
2. Match the YAML `description` triggers (`Load this when …` / `Use this when …`)
   and read the full `SKILL.md` before acting. Treat `description` as a
   load-bearing public contract.
3. When a selected skill declares `load_with`, load each named skill first or
   alongside it. The declaration applies in the direction listed; installation
   dependencies use `depends_on`.
4. Treat per-skill runner sections as consumer contracts unless a helper lives
   in that skill directory or package (e.g. `msdmd/collect.py`,
   `llms/build.py`).

## Repo editing doctrine

- **Edit here first; keep indexes honest**: When adding, renaming, or removing a
  skill, synchronize `skills.json`, `README.md`, `ORG_DISTRIBUTION.md`,
  `AGENTS.md`, `CLAUDE.md`, `skills/` Codex adapters (`tools/build_codex_plugin_skills.py --apply`),
  `llms.txt`, and `skill-lib_msdmd.ts`. See [`skill-build/SKILL.md`](skill-build/SKILL.md)
  (including the narrative compression invariant: one authoritative home per
  concept, one semantic job per clause, repetition only when it changes execution).
- **Unknowns stay `hmmm`**: Never guess missing metadata or unsupported reader
  fields.
- **Native-first modules**: New module work starts with native manifests,
  schemas, and design records; use supplemental `MODULE_BUILD` blocks only for
  unexpressed facts (purpose, surfaces, boundaries, tests, rollout, rollback
  required; see `meta-module-build/SKILL.md`).
- **Source vs test ownership**: Source modules own `CONTRACTS`; test modules own
  `CHECKS`. Never put test `call:` topology in source contracts.
- **No parser forks or invented build commands**: Propose extensions in `msdmd`
  rather than forking parser dialects. Use the declared packaging commands in
  [`pyproject.toml`](pyproject.toml) and [`setup.py`](setup.py), and the checks in
  [`tools/README.md`](tools/README.md) and `.github/workflows/ci.yml`; do not
  invent commands for absent root `package.json` or `Makefile` files.
- **LLM instructions**: Edit source `LLMS` blocks first, then run
  `python -m llms.build --root . --out llms.txt --apply` (`llms-build/SKILL.md`).

## Skill routing

Load the matching `<skill>/SKILL.md` whenever work enters its scope:

- **Metadata & module specs**: `msdmd` (native-first metadata & blocks),
  `doc-build` (docs/docstrings), `cap-build` (capabilities/APIs), `deps-build`
  (dependencies), `owner-build` (stewardship), `test-build` (contracts/checks),
  `meta-module-build` (module build contracts), `risk-boundary-build` (effect &
  trust boundaries), `ratios` (`loc_comments`, `imports_exports`, `calls_definitions`),
  `manifest` (living spec in `CLAUDE.md`), `llms-build` (`llms.txt`),
  `typed-meta-frontend` (metadata-driven TypeScript UI),
  `constructive-frontend-assembly` (executable capability composition and continuity).
- **Canon, prose & elicitation**: `canon` (org doctrine vs local practice),
  `domain-claims` (domain-qualified terms before canon/provenance),
  `meta` (consult current METAPAT for consequential conceptual distinctions),
  `char-compress` (context compression preserving flesh, frozen bones, transforms, `hmmm`),
  `visitor-intro` (repo onboarding tour), `adaptive-elicitation` (one neutral
  question per turn after harvesting context), `plain-lens` (subordinate
  plain-language/multi-lens views), `thought-lens` (freeze claim kernel before
  translating coined/fragmentary thought).
- **UCNS, EPAC & Stack**: `gonol-build` (resolve current UCNS authority and exact owning Stack research workspace first; EDCM is measurement/evaluation only),
  `ucns-option-selection` (hard eligibility/evidence gates + scoped ratification),
  `epac-selection-display` (pin source/receipt/renderer; read-only WebMCP),
  `interdependent-work-graph` (multi-repo authority/provenance before choosing an
  edit workspace), `stack-update` (coherent `The-Interdependency/stack` mutations),
  `project-incubation-graduation` (qualify, extract, reconsumption, sever),
  `distributed-publication` (multi-source books/reports/archives),
  `construction-recovery` (organization-wide recovery for construction-performance substitutions; discrepancy ledger; SURVIVED/FALSIFIED/UNRESOLVED/BLOCKED/DEPRECATED classification).
- **Agents, orchestration & verification**: `the-interdependency` (org-wide
  protocol, EDCM transcripts, mandatory usage guidance), `agent-instantiation`
  (current A0 Forge creation, PTCNA state forks, archived Python worker execution;
  use `a0p-instancing` for the archived `a0-betatest` backend),
  `loop-eng` (closed Verify→Iterate loops), `agent-ops` (bot permissions,
  approvals, untrusted data, evals, memory, budgets), `pstack-orchestration`
  (bound repo contracts & PASS/FAIL/NOT_RUN evidence), `wdll` (job selection &
  falsifiable completion), `action-calibration` (minimal falsifier vs maximal
  build), `fresh-making` (rebuild stale derived artifacts), `repo-audit-repair`
  (evidence-led repo audits/repairs), `github-tests` (CI/test execution audits),
  `skill-build` (authoring/compliance/tests), `skill-usage` (record material skill
  use; `hmmm` on unknown outcome), `website-builder-journal` (`The-Interdependency.github.io`
  builder records).
- **Interactive apps**: `app-build` (decide persistence/auth before styling;
  signed-out gates need a real sign-in control; excludes skill authoring and
  interdependentway.org file edits).
- **Infrastructure & data**: `vm-mcp` (keep credentials out of model path; choose
  bounded vs `personal-console` explicitly), `ssh-automation` (host trust, stdin/PTY
  boundaries, child-shell isolation), `sql-queries`, `statistical-analysis`,
  `explore-data`, `validate-data`, `data-visualization`.

## Pointers

- [`PRE_EMIT_KERNEL.md`](PRE_EMIT_KERNEL.md) — binding pre-emit kernel, repeated thrice, first consume.
- [`README.md`](README.md) — human overview, skill table, Codex plugin install, launchers, `msdmd` block syntax.
- [`ORG_DISTRIBUTION.md`](ORG_DISTRIBUTION.md) — target repos, `.agents/skills/` install rule, propagation workflow.
- [`RESOURCE_RUN_INVARIANT.md`](RESOURCE_RUN_INVARIANT.md) — binding preflight-and-finish compute doctrine.
- [`CONSTRUCTION_PERFORMANCE_INVARIANT.md`](CONSTRUCTION_PERFORMANCE_INVARIANT.md) — binding rule that claimed functions are performed by declared constructions, not external mechanisms.
- [`skills.json`](skills.json) — machine-readable skill index; [`llms.txt`](llms.txt) — generated root LLM instructions.
- [`tools/README.md`](tools/README.md), [`tools/WORK.md`](tools/WORK.md), [`tools/A0-VAULT.md`](tools/A0-VAULT.md) — helper CLIs, `ai.sh`/`work.sh`/`install_ai.sh`, OpenBao vault setup.
