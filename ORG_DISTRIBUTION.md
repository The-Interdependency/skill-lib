# Organization distribution

This repository is the canonical organization-wide skill library for
The Interdependency.

## Canonical source

All organization-level agent skill edits should happen here first.

Repo-local copies may exist under:

```text
.agents/skills/
```

Propagation PRs should cite this repository and the source commit SHA.

Selected propagation includes the transitive `depends_on` prerequisites from
`skills.json`. For example, `python tools/propagate_skills.py ../a0 --skills
agent-instantiation --apply` installs the requested skill, `wdll`, and the
`a0p-instancing` owner reached by its architecture-routing link.
Verify the result with `python tools/check_consumer_drift.py ../a0
--require-vendored`: the checker requires that same dependency closure, including
its canonical files and referenced doctrine. Missing prerequisites and invalid
dependency graphs fail; unrelated unvendored skills remain outside the subset.

## Installed skills

* `msdmd/` — Module Self-Declared Metadata Markdown
* `doc-build/` — documentation coverage metadata blocks
* `cap-build/` — capability inventory metadata blocks
* `deps-build/` — dependency topology metadata blocks
* `owner-build/` — module stewardship metadata blocks
* `test-build/` — contract-test metadata blocks
* `meta-module-build/` — metadata-first module scaffolding
* `risk-boundary-build/` — runtime risk and permission boundary metadata blocks
* `ratios/` — module composition ratio verification
* `canon/` — canonical-source and doctrine maintenance
* `domain-claims/` — domain-first lexical standing, collision checks, and semantic provenance gating
* `visitor-intro/` — onboarding tour for newcomers landing at any org repo
* `adaptive-elicitation/` — context-first, one-question-at-a-time interviewing for missing task information
* `char-compress/` — skill-lib-owned bone/flesh context compression for handoffs and skill writing; historical notation is not current UCNS mathematics
* `agent-instantiation/` — current A0 Forge creation and PTCNA state forks, archived Python task execution, and recursive spawning evidence
* `a0p-instancing/` — archived a0-betatest (a0p) per-user CRUD + native-ZFAE instancing methodology
* `manifest/` — living-spec generation
* `llms-build/` — root llms.txt generation from LLMS blocks
* `typed-meta-frontend/` — TypeScript self-building frontend generation from backend module metadata
* `constructive-frontend-assembly/` — executable front-end composition, required capability continuity and verified constituent participation
* `plain-lens/` — plain-language, multi-lens companion views of dense canonical text
* `thought-lens/` — raw-thought to audience-legible translation with claim-kernel fidelity and back-translation checks
* `meta/` — consultation router for current METAPAT authority; no frozen doctrine copy
* `gonol-build/` — UCNS gonol objects/constructors/geometry + Stack language-construction research, closure, atomic participation, replay, and honest continuation boundaries; EDCM is measurement/evaluation only
* `ucns-option-selection/` — fail-closed scoped UCNS option comparison, selection, ratification, non-transfer, rollback, and decision receipts
* `epac-selection-display/` — exact provisional EPAC target and representation selection with receipt-backed display, status preservation, and a read-only WebMCP handoff boundary
* `the-interdependency/` — org-wide workflow protocol and usage-guidance doctrine for The Interdependency projects
* `interdependent-work-graph/` — cross-repository identity, authority, coordination, and shared stack-manifest doctrine
* `stack-update/` — fail-closed structural stack update protocol; keeps authority, relation, lifecycle, provenance, manifests, BASE records, and work-graph identity coherent in one transaction
* `project-incubation-graduation/` — incubation, qualification, extraction, release, reconsumption, and implementation-authority graduation doctrine
* `distributed-publication/` — provenance-bearing materialization of one ordered publication from independently owned source units
* `website-builder-journal/` — append-only model-attributed By the builder expansion required for every interdependentway.org modification
* `loop-eng/` — closed-loop engineering doctrine for repeatable Discover→Plan→Execute→Verify→Iterate workflows
* `agent-ops/` — tool-using agent controls for permissions, approval, untrusted content, idempotent runs, evals, memory, redacted logs, and preflight
* `pstack-orchestration/` — evidence-bound GitHub repo and code-task orchestration: task contract, skill dispatch, baseline, PASS/FAIL/NOT_RUN evidence, bounded repair, and autonomy gates
* `fresh-making/` — deterministic derivation freshness, minimal affected rebuild closure, executor-independent restoration, verification, and receipts
* `app-build/` — interactive app and web-surface sequence; durable store before rebuild, msdmd generates the docs from the metadata at the code
* `action-calibration/` — action sizing doctrine for minimal decisive experiments, maximal coherent programs, prerequisite repair, and immediate containment
* `wdll/` — executive job selection, state-transition scope, falsifiable completion, and strategic advancement for spawned work
* `repo-audit-repair/` — evidence-led repository audit, classified findings, authorized repair, and terminal verification
* `construction-recovery/` — source-bound recovery of declared construction performance after substitutions
* `github-tests/` — behavioral tests and GitHub CI evidence, exact-revision audits, truthful gates, reproducibility, security, and resource cost
* `skill-build/` — skill authoring, compliance, and individualized test-suite question workflow
* `skill-usage/` — evidence-bearing local invocation counts and maturity designations
* `ssh-automation/` — fail-closed SSH scripting and copy-paste automation doctrine
* `vm-mcp/` — private VM MCP control plane with loopback-only runtime, non-root shell, systemd host-write confinement, and private-tunnel deployment
* `sql-queries/` — warehouse SQL authoring doctrine (imported, Apache-2.0 — see `ATTRIBUTION.md`)
* `statistical-analysis/` — statistical methods doctrine (imported, Apache-2.0 — see `ATTRIBUTION.md`)
* `explore-data/` — dataset profiling doctrine (imported, Apache-2.0 — see `ATTRIBUTION.md`)
* `validate-data/` — analysis QA doctrine (imported, Apache-2.0 — see `ATTRIBUTION.md`)
* `data-visualization/` — chart-building doctrine (`SKILL.md` imported and, with its local additions, entirely Apache-2.0; the four extension files from `868de86` original, MPL-2.0 — see `ATTRIBUTION.md`)

## Target repos

**Active vendoring consumers** — carry a top-level `.agents/skills/<skill>/`
subset copied from here. These are exactly the repos the scheduled drift
detector (`.github/workflows/consumer-drift.yml`) checks:

* `The-Interdependency/ucns`
* `The-Interdependency/edcm`
* `The-Interdependency/interdependent-lib`
* `The-Interdependency/aimmh`
* `The-Interdependency/ai-tiw`
* `The-Interdependency/eml_ucns`
* `The-Interdependency/zfae`
* `The-Interdependency/pcea`
* `The-Interdependency/metapat`
* `The-Interdependency/ptcna`
* `The-Interdependency/epac`
* `The-Interdependency/stack`
* `The-Interdependency/uchc`
* `The-Interdependency/tiwcg`
* `The-Interdependency/The-Interdependency.github.io`
* `The-Interdependency/openbao`

**Targets not in the drift matrix** (the scheduled verbatim checker would
misreport them, so they stay off the matrix until the reason below changes):

* `The-Interdependency/a0ucns` — an aggregator that embeds whole copies of other
  repos rather than vendoring a top-level `.agents/skills/` subset. Its nested
  embeds carry their own copies; re-sync those from their source repos.
* `The-Interdependency/a0` — no longer vendors a top-level `.agents/skills/`
  subset (historical copies live under `archive/`). `--require-vendored` would
  fail every run. Add it back once it carries a subset.
* `The-Interdependency/a0-betatest` — observe-only mirror (propagation
  checklist hard stop). It also has no top-level subset; historical copies live
  under `archive/`. Do not propagate into it.
* `The-Interdependency/pubskill-lib` — follows its own publication model:
  pinned exact copies and declared redacted/derived copies. Exact-copy identity
  is checked by pubskill-lib's `skill-source.yml`, not by this verbatim
  consumer-drift job, which would treat the declared char-compress redaction as
  drift.

**Archived or superseded** — not active drift consumers:

* `The-Interdependency/edcmbone` — archived; maintained EDCM work lives in `edcm`
* `The-Interdependency/PTCA`, `The-Interdependency/pcna` (→ `ptcna`)

Add a repo to the active list — and the drift matrix — once it carries a
canonical `.agents/skills/` subset.

## Attributed METAPAT reference export

The owner has authorized [METAPAT for agents](exports/metapat/README.md) as a
named, attributed public reference bundle. `exports/metapat/` owns the agent-use
guide and exact source-selection manifest. It carries no duplicate canonical
doctrine: the public consumer retrieves the selected bytes from the pinned
METAPAT revision. METAPAT remains the canonical owner.

pubskill-lib may distribute those unchanged sources, their license and source
statuses, and the exact exported guide under `bundles/metapat/`. This reference
bundle is separate from generic organization templates and the installed skill
catalog. It requires no organization-name substitution. The template leak gate
and the org-only status of `meta/SKILL.md` remain applicable to their existing
surfaces. Update an export by pinning the reviewed source commit; source
publication on a review branch must be labeled as such until merged.

## Public templates

The [organization's visitor tour](visitor-intro/SKILL.md) owns the onboarding
procedure. Its approved [portable visitor-intro template](exports/visitor-intro/)
keeps the landing-repository tour, reading order and explicit unknowns. Each
consumer supplies its own display name and pointers to its overview and
repository map. The organization's repository names, project relationships,
founding documents and default recommendations stay in the original skill.

Edit the portable template here. The public distribution pins a merged commit
and copies the three template files unchanged. Its CI runs `fill --verify` to
check template sources against its organization-term denylist and verify the
locked template and example output. A normal fill validates the consumer's
fields and renders their copy. The source template lives outside the MCP
catalog and ordinary skill propagation. Only the filled copy belongs in a
consumer's active skill tree.

## Collection points

Every consuming repo should eventually carry a root collection point:

```text
<reponame>_msdmd.ts
```

Use `python -m msdmd.collect --root . --repo <repo> --out <reponame>_msdmd.ts`
when the repo can run the collector locally. A provisional hand-seeded collection
point is allowed only when it records a `hmmm` gap explaining what local
generation still needs.

`skill-lib_msdmd.ts` is the generated root collection point for this canonical
repo. Regenerate it from owning native and supplemental sources, never by editing
the projection:

```bash
python -m pip install -r msdmd/requirements.txt
npm ci --ignore-scripts --prefix msdmd
python -m msdmd.collect --root . --repo The-Interdependency/skill-lib --snapshot-identity --import-path ./msdmd/collection --out skill-lib_msdmd.ts --strict
python -m unittest tests.test_msdmd_native_contract_docs
```

Native reader runtimes must be installed where the collector runs, from the
skill's own directory (`msdmd/` here, `.agents/skills/msdmd/` in consumers):
`python -m pip install -r <skill>/requirements.txt` and
`npm ci --ignore-scripts --prefix <skill>` (Node required). The collector exits
**3** without writing when a runtime is missing or a native reader worker
fails, prints no complete result or times out (opt-out:
`--allow-missing-reader-runtimes`, which writes output marked
`runtime-unavailable` and still warns) and **4** without writing when the
`--import-path` helper is older than the schema-2 output
(`MSDMD_COLLECTION_HELPER_VERSION`; fix by propagating the current skill, or
opt out with `--legacy-blocks-only`). It exits **5** without writing when git
cannot list the visible files (for example git missing from PATH) or the root
is ignored by an enclosing repository; there is no opt-out, so run it in a
readable git checkout. `--check` reports 5, not drift. All three are reported in
one run, with precedence 5, then 3, then 4.

The shipped collector defaults to schema 2. It integrates supported native facts
through `msdmd/readers.py` and supplemental MSDMD blocks through the universal
parser path. Its legacy/block-only output remains available only as an explicit
compatibility path and cannot silently represent native facts. In
`--legacy-blocks-only` mode the universal parser is lexical rather than
syntax-aware: block-shaped text in source strings or fixtures can be promoted
when it matches the selected line-comment fence syntax. Treat that output as a
block inventory only, not native coverage, identity validation, or behavioral
evidence.

The schema-2 reader matrix is implemented in bounded subsets rather than as a
claim to every metadata convention. Recognized unsupported, ambiguous,
unreadable, dynamic, or out-of-scope inputs remain visible findings. `gaps` is
only the expected-block adoption result: an empty `gaps` array means there are no
requested `--expected-block` adoption gaps. Native `--require-fact` obligations
are reported through `requirements` and diagnostics, and `--strict` makes
unresolved required scope fail the command. Deferred limitations are declared in
the collector's owning metadata; they are not missing-block gaps. The generated
file and its inputs travel in one Git commit; the replay test checks their bytes.

Python repositories may additionally generate source-bound per-module sidecars:

```bash
python -m msdmd.module_projection --root . --repo <repo> --revision <exact-revision> --out-dir .msdmd/modules --write
python -m msdmd.module_projection --root . --repo <repo> --revision <exact-revision> --out-dir .msdmd/modules --check
```

This partial reader covers Python declarations, signatures, decorators,
docstrings, and structurally attached line comments. It does not replace
`<reponame>_msdmd.ts` and is not a repository-wide native coverage verdict. Keep
generated sidecars with the exact source and reader identity that their headers
record.

## Propagation checklist

Use `docs/propagation-checklist.md` for the concrete source-change →
target-repo PR sequence. Use `docs/runner-config-guidance.md` before judging
coverage. Distinguish schema-2 supported readers, legacy block-helper scans,
unsupported native discovery, including manifests, CODEOWNERS, documentation,
extensionless and unsupported sources. Record every exclusion and its reason,
including frozen research artifacts, archives, generated trees, and vendored
`.agents/skills/` copies. Declared scope can exclude them from live-module
obligations without hiding them from accounting.

## Rule

Before assigning a stack-level task to one repository, agents should read:

```text
.agents/skills/interdependent-work-graph/SKILL.md
```

Resolve the exact participating repository and evidence-source identities first. Repository boundaries remain authority and provenance boundaries, not agent-attention boundaries.

Before changing the structure of `The-Interdependency/stack` — including participant,
pin, authority, relation, workspace, BASE, extraction/graduation, or architecture
projections — agents should read:

```text
.agents/skills/stack-update/SKILL.md
```

Load `interdependent-work-graph` and `the-interdependency` with it. Treat the mutation as one coherent
transaction: update every affected authority/provenance projection, remove superseded
claims, recompute the work-graph digest, and require the stack consistency checker to
pass before merge.

Before deciding whether a component born inside a stack, integration, laboratory, or incubator repository should become an independent repository/package, or before extracting, publishing, reconsuming, or declaring such a component graduated, agents should read:

```text
.agents/skills/project-incubation-graduation/SKILL.md
```

Load `interdependent-work-graph` once the transition crosses repository boundaries. Graduation transfers implementation/public-contract authority only after qualification, release, and downstream reconsumption; it does not transfer semantic, proof, theorem, measurement, certification, or empirical status.

Before assembling one textbook, report, standard, corpus, archive, or public reading sequence from source-owned units distributed across repositories or independently owned files, agents should read:

```text
.agents/skills/distributed-publication/SKILL.md
```

Load `interdependent-work-graph` with it. Preserve ordered source identity, source-local licenses and statuses, correction routing, fail-closed production retrieval, explicit fallback, static reading access, and provenance in the published build artifact.

Before modifying any file in `The-Interdependency/The-Interdependency.github.io`, agents should read:

```text
.agents/skills/website-builder-journal/SKILL.md
```

Every website change transaction must append at least one new `By the builder` record containing date, time, and model provenance per `website-builder-journal/SKILL.md`. Use the independent research allowance defined in the canonical skill before composing. The model chooses the subject and stops when it has properly explicated it. The journal append satisfies the transaction and does not recursively require another append.

Before creating a new module, route, service, adapter, schema, worker,
engine, UI panel, migration, or experiment, agents should read:

```text
.agents/skills/meta-module-build/SKILL.md
```

New module work starts with source-linked planning information from existing
native manifests, schemas, and design records. Use supplemental `MODULE_BUILD`
entries only for otherwise unexpressed information; do not demand a second copy.
Purpose, surfaces, boundaries, tests, rollout, and rollback remain required.
Unsupported extraction and unknown fields stay `hmmm`, not missing information.

Before creating or maintaining a root `llms.txt`, agents should read:

```text
.agents/skills/llms-build/SKILL.md
```

Root LLM instructions remain owned by their source declarations. The shipped
llms-build runner publishes existing source `LLMS` blocks; edit those blocks and
regenerate their projection. Native instruction readers remain a contract, so
unsupported native sources stay `hmmm` rather than requiring duplicate blocks.

Before translating raw, recursive, context-heavy, fragmentary, coined, or
private-language thought for another human audience or public surface, agents
should read:

```text
.agents/skills/thought-lens/SKILL.md
```

Recover and freeze the claim kernel before changing vocabulary. Reduce the
context required from the reader without strengthening, flattening, or silently
completing the thought; use `hmmm` where a bridge remains unresolved. Use
`plain-lens` instead when the source is already a stable dense document.

Before promoting a word or phrase into canon, a theorem, schema, ontology, encoding,
or other semantic control surface, agents should read:

```text
.agents/skills/domain-claims/SKILL.md
```

Establish the applicable domain-qualified sense and resolve collisions before
attaching provenance or authorizing structure.

Before constructing, reviewing, replaying, or extending UCNS gonols, agents should read:

```text
.agents/skills/gonol-build/SKILL.md
```

Resolve the current UCNS source and evidence identities first. Preserve closure and
atomic promotion, require explicit occurrence-addressed function plans, and do not
restore the superseded `gonal-morphology` language model.

Before selecting among UCNS options or declaring a scoped winner, agents should read:

```text
.agents/skills/ucns-option-selection/SKILL.md
```

Freeze scope, candidates, hard gates, evidence, policies, authority, and
ratification before outcome comparison. Do not let scores compensate for failed gates
or transfer a scoped result into universal UCNS canon.

Before selecting an EPAC artifact and representation for a human-facing or
WebMCP display, agents should read:

```text
.agents/skills/epac-selection-display/SKILL.md
```

Pin the provisional EPAC source, exact target, receipt, and available renderer;
preserve research standings, nonclaims, sealed-comparison boundaries, and `hmmm`;
and keep the WebMCP server a read-only registry/handoff rather than an EPAC
executor.

Before choosing between the smallest decisive action and a maximal coherent program,
selecting the highest-leverage next step under constrained time, attention, money,
compute, or coordination, or deciding whether a bounded falsifier should precede a
full build, agents should read:

```text
.agents/skills/action-calibration/SKILL.md
```

Name the decision, preserve load-bearing invariants, compare complete cost vectors,
freeze outcome-conditioned escalation rules, and let `loop-eng` execute the selected
bounded loop.

Before designing, reviewing, hardening, or implementing a tool-using bot or agent,
agents should read:

```text
.agents/skills/agent-ops/SKILL.md
```

Bind least privilege, human approval for irreversible effects, untrusted-content
fences, idempotent side effects, evals, partitioned memory, and redacted logs.
Cross-load `loop-eng` for iterative execution, `risk-boundary-build` for effect
declarations, `action-calibration` for action size, and `github-tests` for CI
evidence. Selected propagation installs `loop-eng`, `risk-boundary-build`, and
`action-calibration` with this skill, including the `msdmd` and
`meta-module-build` closure of `risk-boundary-build`. `github-tests` stays a
prose cross-load: its `repo-audit-repair`, `test-build`, and `msdmd` closure is
not an install requirement. Public OWASP, NIST, CISA, and NCSC documents remain
external recommendations.

Before starting GitHub repository or other code-checkout work that needs a bound
task contract, evidence, or autonomy gates, agents should read:

```text
.agents/skills/pstack-orchestration/SKILL.md
```

Bind repo, task, observable success, scope, access, stop conditions, baseline
commit/diff, and rollback before editing. Reproduce the baseline before patching.
Record each required check as PASS, FAIL, or NOT_RUN bound to the tested SHA.
Do not fan out until one unit verifies. Do not merge, force-push, or push to a
protected branch without the owner's explicit go-ahead; when merge is approved,
pin a merge commit to the verified head SHA. An agent's say-so is never approval.
Cross-load `agent-ops` for irreversible-effect approval and `github-tests` for
CI evidence; those remain prose cross-loads, not install dependencies.

Before auditing or auditing and repairing an existing repository, agents should read:

```text
.agents/skills/repo-audit-repair/SKILL.md
```

Resolve exact repository identity and authority first; select checks from actual
repository claims; classify defects separately from environment, external service,
policy, and `hmmm`; repair only the owning layer under the user's authorization; and
verify merge, release, and deployment as distinct terminal states when applicable.

Before writing, reviewing, or troubleshooting repeatable SSH automation or a
large terminal paste that contains SSH, agents should read:

```text
.agents/skills/ssh-automation/SKILL.md
```

Fail closed on endpoint identity and host-key trust, preserve local/remote shell
boundaries, and keep bulk pasted error handling inside a child shell.

Before giving an MCP-capable agent operational contact with a private VM, agents should read:

```text
.agents/skills/vm-mcp/SKILL.md
```

Keep SSH/OS Login credentials outside the model path, install the service loopback-only and non-root, establish private authenticated transport, prove read-only contact before enabling shell execution, and add privileged administration only as named bounded capabilities rather than a generic root shell.

Existing files are not retroactively noncompliant merely because they predate
this skill.

## hmmm

Target-repo propagation is not complete just because `skill-lib` is updated.
Each target repo still needs a repo-local propagation PR, source commit SHA,
collection point, and local verification record.
