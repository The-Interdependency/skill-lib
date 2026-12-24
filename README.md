# skill-lib

Start here for canonical agent skills and the [installable MCP server](#run-skill-lib-as-an-mcp-server).
For a CLI that inspects a repository and writes findings, start at [pubskill-lib](https://github.com/The-Interdependency/pubskill-lib#quickstart).

| What are you changing? | Where does it belong? |
|---|---|
| Skill instructions, MSDMD readers or their contracts | Here in the owning skill. |
| Public CLI behavior, fixtures or packaging | [pubskill-lib](https://github.com/The-Interdependency/pubskill-lib). |
| Hosted inspection or deployment | [pubskill-lib's hosted integration](https://github.com/The-Interdependency/pubskill-lib/blob/main/HOSTED.md). |
| Organization doctrine or a proposed portable adaptation | Here first. See [public distribution](ORG_DISTRIBUTION.md#public-templates). |

A portable library of agent skills built on **msdmd** — Module Self-
Declared Metadata in Markdown. MSDMD consumes metadata already expressed in
native code, documentation, manifests, schemas, tooling, and evidence formats;
its own comment blocks supplement information not already expressed adequately.
The [foundational skill](msdmd/SKILL.md) and
[convention catalogue](msdmd/references/metadata-conventions.md) define the
native-first contract. The schema-2 collector now integrates supported native
source/document readers through the versioned reader registry, while the
universal MSDMD-block parser remains available for supplemental declarations.
Recognized unsupported inputs stay visible as explicit unknowns rather than being
treated as implemented readers. Unrecognized metadata dialects are not evidence of
complete inspection.

Licensed under MPL-2.0 (relicensed from MIT; weak copyleft — embed anywhere,
changes to these files must be published). The canonical install path inside a
consuming repo is `.agents/skills/<skill-name>/`; every target repo in
The Interdependency follows this convention (see
[`ORG_DISTRIBUTION.md`](ORG_DISTRIBUTION.md)). Other paths like
`.skills/` or `.local/skills/` also work as long as your agent harness
walks them.

Agents consuming this lib should start at
[`AGENTS.md`](AGENTS.md); a machine-readable index of skills is at
[`skills.json`](skills.json). Root LLM-facing instructions are generated
into [`llms.txt`](llms.txt) from self-declared `LLMS` blocks.

Narrative maintenance: see the [reviewed compression inventory and preservation checks](docs/narrative-migration/README.md).

## Run skill-lib as an MCP server

From this checkout, install with `python -m pip install .` in a Python 3.12+
environment. The wheel includes the canonical catalog, skill instructions and
indexed supporting files. An MCP client can launch the installed server over
stdio with this configuration. Use the executable's absolute path if the client
runs with a different `PATH`.

```json
{
  "mcpServers": {
    "skill-lib": { "command": "skill-lib-mcp", "args": [] }
  }
}
```

The server also accepts local Streamable HTTP connections. Run
`skill-lib-mcp --transport streamable-http` and connect to
`http://127.0.0.1:8000/mcp`. Use `--port` to select another port.

| MCP tool | What the client receives |
|---|---|
| `list_skills` | Names, descriptions and instruction hashes. An optional `query` filters the list. |
| `activate_skills` | For the requested `roots`, each skill in the declared dependency and co-load closure appears once, with its inclusion reasons. Hard prerequisites come first. |
| `read_skill` | The exact Markdown and SHA-256 of one named skill. |
| `list_skill_files` | The skill's indexed supporting files and their revision-specific resource URIs. |
| `read_skill_file` | The text of a listed file. |

Clients that use resources can read `skill-lib://catalog/index`,
`skill-lib://catalog/skills/msdmd`, or a URI returned by `list_skill_files`.
To restrict disclosure, repeat `--allow-skill NAME` for every permitted skill.
Activation fails if a required dependency falls outside that scope.

On first activation, send just the roots, for example
`{"roots":["typed-meta-frontend","distributed-publication"]}`. On later calls,
the client can send a `retained` object mapping skill names to the SHA-256 of
the instructions still present in the current model context. The server omits
those bodies and resends missing or changed ones. After compaction, omit any
revision whose full text the client can no longer confirm.

### Repository audit by URL

In a Python 3.12+ POSIX environment with Git, install the server and start it:

```sh
python -m pip install .
skill-lib-mcp --repo-audit-dir ./audits
```

For JavaScript and TypeScript, install the locked compiler beside the installed MSDMD worker and point the source reader at the same compiler before starting the server:

```sh
reader=$(python -c 'from msdmd import collect; from pathlib import Path; print(Path(collect.__file__).parent)')
npm ci --prefix "$reader" --ignore-scripts --no-audit
export PUBSKILL_TYPESCRIPT="$reader/node_modules/typescript/lib/typescript.js"
export PUBSKILL_NODE="$(command -v node)"
```

Call `audit_repository` with `{"url":"https://github.com/OWNER/REPO"}`. Humans can run `pubskill-inspect https://github.com/OWNER/REPO --out ./audits`. Both clone the default branch once. The HTML and JSON identify the commit and are written together under the returned audit ID. Open `human.html` in a browser. MCP clients can read either graph URI or call `read_audit_graph` with the audit ID, filename as `name`, and the previous page’s `next_offset`. With a skill allowlist, include `repo-audit-repair` and `msdmd`.

UCHC is required for the URL audit. Python and JS/TS flow readers receive byte-checked source reconstructed from ordered, replayed scalar slots. The catalog supplies language-qualified slots for Python and TypeScript. JS, JSX and TSX use the shared Unicode profile. Ruby and Fortran have physical-source coverage. The C, C++, Java and Rust constructors also emit declaration, reaching-write and return evidence for their admitted integer-function profiles. Each file records its coverage or refusal.

For each resolved call the auditor closes and reopens a UCHC ordered tree containing the caller index, callee index, line and site ordinal. Its profile binds the checkout and sorted symbol table. The recovered endpoints drive intra/interfile classification and the independent MSDMD cross-check. Model schema 2 includes the table, profile, file receipts and individual call roots. Rebuilding the tuple with `uchc_construction.ordered_tree.close_tree` reproduces its root. A failed stage is published in both views with its reason and scope. Verified files and calls survive. When UCHC is unavailable, MSDMD runs independently and the receipt reports UCHC as failed. An unused native import or an unresolved callback remains visible at its own evidence level.


### Qualify the rule scorer and plan tests

Add `--scorer-roots STACK UCHC UCNS EDCM` to the server command to expose
`qualify_rule_scorer` for a visible `action-calibration` skill. The server reads
the installed scorer by digest. Stack constructs its source and executes the
admitted syntax over native geometry values and state, then uses EDCM to compare
process observations with a separately authored expected result. Two discovery IDs with the same predictions must count as one
signature. The receipt identifies the program, contract, reconstruction and
failed observations. The [qualification workflow](.github/workflows/scorer-qualification.yml)
lists the four exact revisions and supported replay runtime.

For a local replay with the same four checkouts:

```sh
python -m skill_lib.qualification --stack "$STACK" --uchc "$UCHC" --ucns "$UCNS" --edcm "$EDCM"
```

Exit 0 means the scorer met this contract, 1 means a counterexample was
observed, and 2 means the evaluation could not establish a result.

### Qualify a declared skill across representations

`rule-scorer/1` is the first registered qualification profile. The native
Markdown frontmatter in [rule identification](action-calibration/references/rule-identification.md)
binds three distinct source requirements to independent process cases. MSDMD
collects that declaration, while the qualification consumes the exact packaged
Markdown and scorer identities. The stable `python-edcm` receipt lane now uses
Stack's pinned native source constructor and native value/state reducer, with
`execution="native-geometry-source-v5"`; the separate translation
lane retains Stack #157's Rust forge. CPython, Rust and reverse-generated Python independently execute the same
inputs. The receipt requires exact observations, a targeted failing case for
each seeded defect, unaffected passing cases and explicit unsupported-source /
input refusals. No arbitrary Markdown interpretation, general language compiler,
or native effect instrumentation is claimed.
The Rust lane supplies conventional translation compatibility evidence; the
native source execution receipt supplies the geometric runtime evidence.
The native v5 receipt binds all ten declared capacities and reports heap
objects, direct heap slots, and constructed ordinal-ray units. Missing,
noninteger, negative, or over-capacity counters are refused; a different
producer profile requires a separately qualified consumer revision.
Value observation is bounded to depth 256, separately from call depth and
active expression/statement reduction depth.

With the seven checkout roots at the exact revisions in
[the qualification workflow](.github/workflows/scorer-qualification.yml),
CPython 3.12.16, Rust/Cargo 1.85.0, local pip/setuptools/wheel, and the
locked Cargo dependencies cached or network-accessible:

```sh
python -m skill_lib.skill_qualification rule-scorer/1 \
  --python-roots "$STACK" "$UCHC" "$UCNS" "$EDCM" \
  --rust-roots "$RUST_STACK" "$RUST_UCHC" "$RUST_UCNS"
```

Use separate producer checkouts for the native geometry and Rust translation
profiles; their UCHC and UCNS revisions differ. The CLI returns 0 for qualified, 1 for failed
observational/control obligations, and 2 for unavailable or unresolved scope.
To use the registered profile over MCP, add both `--scorer-roots STACK UCHC UCNS EDCM`
and `--rust-scorer-roots RUST_STACK RUST_UCHC RUST_UCNS`, then call
`qualify_skill` with `{"profile":"rule-scorer/1"}`. The tool is absent unless
both root sets are configured and `action-calibration` is visible. It accepts
no caller-supplied source, commands, or expected results. `qualify_rule_scorer`
runs the native geometry lane alone. The local `qualify_python_contract` API
retains its historical interpreted profile and pins for explicit compatibility
use; it is never an automatic fallback for a refused native construction.
The native receipt must name the exact source/value/reducer profiles, producer
revisions and declared process adapters. Version 2 binds both call depth and
active expression/statement reduction depth to 64. Evaluator refusal cannot
be overridden by source `finally` handling. Geometric qualification is bounded
to those constructions and observations; it does not establish unrestricted
Python execution or arbitrary English compilation.

Add `--enable-obligation-plan` to expose `plan_obligation_tests` for a visible
`test-build` skill. It accepts a schema-2 collection and optional required-field
selectors and returns candidate tests with their source and declared witnesses.
The [planning guide](test-build/SKILL.md#planning-candidates-from-a-collection)
also covers the checkout CLI and its exit codes.

## What's inside

| Skill | Purpose |
|---|---|
| [`msdmd/`](msdmd/SKILL.md) | The foundational native-first metadata contract: convention discovery, provenance, conflicts, information coverage, and supplemental block syntax. The schema-2 collector integrates native source/document readers with qualified identities, required-fact policies and explicit unknowns; Python module projections share its attachment reader. |
| [`doc-build/`](doc-build/SKILL.md) | Applies native-first msdmd to documentation comments and source-linked documents; supplemental `DOCS` entries cover remaining obligations. Reader support and missing information stay distinct. |
| [`cap-build/`](cap-build/SKILL.md) | Consumes native signatures, exports and API schemas; supplemental `CAPABILITIES` entries add otherwise unexpressed intent. Declared surfaces are not verified behavior. |
| [`deps-build/`](deps-build/SKILL.md) | Consumes native imports, manifests and build metadata at their owning scopes; supplemental `DEPENDENCIES` entries add remaining architectural intent. |
| [`owner-build/`](owner-build/SKILL.md) | Consumes provider-specific native ownership/review rules; supplemental `OWNERS` entries add missing stewardship information. Review assignment does not automatically establish operational ownership. |
| [`test-build/`](test-build/SKILL.md) | Consumes supported native obligations and witnesses or supplemental `CONTRACTS` / `CHECKS`; preserves source/test ownership, explicit linkage and no-exec audits. Native evidence readers remain a contract. |
| [`meta-module-build/`](meta-module-build/SKILL.md) | Consumes native manifests, schemas and planning records before requesting supplemental `MODULE_BUILD` information. Boundary, test, rollout and rollback obligations remain required. |
| [`risk-boundary-build/`](risk-boundary-build/SKILL.md) | Consumes native permission, configuration and effect declarations before supplemental `BOUNDARIES` information. Declared controls are not verified enforcement. |
| [`ratios/`](ratios/SKILL.md) | Applies msdmd → module composition ratio verification. Each computer-covered source module records `loc_comments`, `imports_exports`, and `calls_definitions` at its opening and closing source boundaries (not a fenced block; a valid line-1 shebang may precede opening RATIOS; JSON/Markdown are out of scope); the reference `ratios_check.py` recomputes Python values and checks for drift and misplacement. |
| [`manifest/`](manifest/SKILL.md) | Living-spec generator (msdmd family). Derives observable repo facts from `pyproject.toml` + the tree and splices them into a machine-owned marked block in `CLAUDE.md`, with a CI `--check` drift gate. |
| [`llms-build/`](llms-build/SKILL.md) | Native-first instruction-publication contract; shipped `python -m llms.build` still generates root `llms.txt` from existing `LLMS` blocks only. Native readers remain unimplemented. |
| [`typed-meta-frontend/`](typed-meta-frontend/SKILL.md) | Applies msdmd-aligned backend metadata → TypeScript self-building frontend. The UI discovers every module, displays its living spec, exposes every declared editable field, preserves read-only reasons and `hmmm`, and tests metadata-to-field coverage. |
| [`constructive-frontend-assembly/`](constructive-frontend-assembly/SKILL.md) | Builds an executable UI, CLI or API composition from source-owned capabilities; verifies producer/consumer participation, preserves required prior behavior and exposes unresolved joins. |
| [`canon/`](canon/SKILL.md) | Canonical-source and doctrine maintenance. Helps agents decide what is source-backed canon, proposed canon, or `hmmm` before changing skills or org doctrine. Independent of msdmd. |
| [`domain-claims/`](domain-claims/SKILL.md) | Domain-first lexical and semantic governance. Before a word becomes a theorem term, ontology primitive, schema field, encoding label, or other control surface, establish the domain-qualified sense, scope, exclusions, collision status, and standing that later provenance may attach to. Independent of msdmd. |
| [`visitor-intro/`](visitor-intro/SKILL.md) | Onboarding tour skill. Lets any agent give a coherent, repo-aware orientation to newcomers landing at any The-Interdependency repo, without inventing org-level facts. Independent of msdmd. |
| [`adaptive-elicitation/`](adaptive-elicitation/SKILL.md) | Adaptive context-first interviewing. Harvests known context before asking, asks one neutral question at a time, consumes volunteered facts, adapts the next question to the answer, and preserves unresolved material as `hmmm`. Independent of msdmd. |
| [`char-compress/`](char-compress/SKILL.md) | Skill-lib-owned bone/flesh context compression (historical text-stack notation, not current UCNS mathematics) for agent handoff and skill writing. Preserves irreducible flesh, frozen bones, transforms, and `hmmm`; drops only safely regenerable scaffold. Independent of msdmd. |
| [`agent-instantiation/`](agent-instantiation/SKILL.md) | Current A0 Forge creation and PTCNA state forks, archived Python worker lifecycle, run lineage, and how to verify recursive task execution. |
| [`a0p-instancing/`](a0p-instancing/SKILL.md) | Archived `a0-betatest/archive/backend/` instancing (a0p): agents are per-user CRUD `AgentInstance` entities bound to a `CharacterSheet`, each owning a trained native ZFAE weight bank; no spawn/fork/merge — only volatile sub-context memory. Covers create→train→readiness-gate→mode inference→sentinel/override→safetensors checkpoint. Independent of msdmd. |
| [`plain-lens/`](plain-lens/SKILL.md) | Plain-language, multi-lens companion views of dense canonical text — easier on-ramps that do not replace or talk down to the source. Domain/audience/role lens selectors, progressive-disclosure reading UX, static fallback for dynamic pages, and EDCM-style body-vs-footnote tension readings. Independent of msdmd. |
| [`causal-explainer-video/`](causal-explainer-video/SKILL.md) | Writes short-form educational video scripts and visual cue sheets as a causal problem-solution chain on one persistent cutaway stage, with named sticky labels and a seamless loop. |
| [`thought-lens/`](thought-lens/SKILL.md) | Translation compiler for raw, context-heavy thought. Recovers a claim kernel before rendering audience/surface-specific language, preserves claim force and operators, introduces coined terms only after their ordinary meaning lands, and back-checks for fidelity and remaining context debt. Independent of msdmd. |
| [`meta/`](meta/SKILL.md) | Consultation router for current METAPAT. Retrieves the authoritative repository when a conceptual relation, distinction, boundary, transformation, scale, or cross-domain correspondence would constrain downstream work; carries no frozen METAPAT doctrine here. Independent of msdmd. |
| [`gonol-build/`](gonol-build/SKILL.md) | UCNS gonol objects/constructors/geometry + Stack language-construction research discipline. Preserves closure, atomic participation, exact source/occurrence identity, provenance, honest `hmmm`, and scoped replay; EDCM is measurement/evaluation only. Independent of msdmd. |
| [`ucns-option-selection/`](ucns-option-selection/SKILL.md) | Fail-closed UCNS option-selection rubric. Freezes scope, candidates, authority, gates, policies, and evidence boundaries; requires complete execution, falsification, replay, purpose-relative comparison, non-transfer, rollback, and explicit ratification; refuses compensating scores and universal promotion from local evidence. Independent of msdmd. |
| [`epac-selection-display/`](epac-selection-display/SKILL.md) | Evidence-bound EPAC target selection and display. Resolves an exact provisional source, target, receipt, and available renderer; preserves standing, `selection_effect`, nonclaims, sealed-comparison boundaries, and `hmmm`; and keeps the WebMCP surface a read-only repository-and-skill handoff rather than an EPAC executor. Independent of msdmd. |
| [`the-interdependency/`](the-interdependency/SKILL.md) | Workflow and protocol for code building, researching, GitHub maintenance and updates, EDCM transcript assembly for analysis, and anything that touches The Interdependency organization or The Interdependent Way projects. Enforces structure preservation (neurodivergence-compatible), mandatory usage guidance in all artifacts, framework-aligned EDCM analysis, and org-standard GitHub hygiene. Independent of msdmd. |
| [`interdependent-work-graph/`](interdependent-work-graph/SKILL.md) | Cross-repository coordination doctrine. Resolves exact participating commits, authority roles, work relations, non-transfer boundaries, shared stack manifests, and validation/materialization order before a stack-level task is reduced to one repository. Independent of msdmd. |
| [`stack-update/`](stack-update/SKILL.md) | Fail-closed structural update protocol for `The-Interdependency/stack`. Makes participant, authority, relation, lifecycle, placement, manifest, and BASE changes one coherent transaction and requires a deterministic consistency gate before merge. Co-loads `interdependent-work-graph` and `the-interdependency`. |
| [`project-incubation-graduation/`](project-incubation-graduation/SKILL.md) | Incubation-to-independent-project graduation doctrine. Qualifies emergent candidates, preserves provenance through extraction, creates a new implementation-authority boundary, releases the artifact, and requires the former forge to reconsume the release before graduation is complete. Independent of msdmd. |
| [`distributed-publication/`](distributed-publication/SKILL.md) | Provenance-bearing publication from distributed source owners. Builds ordered textbooks, reports, standards, corpora, archives, and public reading surfaces from exact source identities while preserving source-local licenses and statuses, fail-closed production retrieval, explicit fallback, correction routing, and public build provenance. Loads with `interdependent-work-graph`. Independent of msdmd. |
| [`website-builder-journal/`](website-builder-journal/SKILL.md) | Append-only builder-journal contract for `interdependentway.org`. Every website modification transaction reserves the independent diary research allowance in the skill and adds a model-authored entry with date, time and truthful model provenance; subject and length remain discretionary, and the public journal remains a collapsible tree. Independent of msdmd. |
| [`loop-eng/`](loop-eng/SKILL.md) | Loop engineering for designing closed feedback cycles (Discover→Plan→Execute→Verify→Iterate), single-agent and fleet loops with subagent maker/checker separation, and automated verify-iterate workflows. Integrates with a0p/AIMMH orchestration, EDCM Verify stages, skill-lib Skills, and structure-preserving practices. Independent of msdmd. |
| [`agent-ops/`](agent-ops/SKILL.md) | Vendor-neutral procedure for tool-using bots and agents: permissions, human approval, untrusted content, idempotent lifecycle, evals, partitioned memory, redacted logs, and preflight. Installs with `loop-eng`, `risk-boundary-build`, and `action-calibration` (`risk-boundary-build` still brings `msdmd`). Cross-loads `github-tests` in prose; that skill is not an install dependency. |
| [`pstack-orchestration/`](pstack-orchestration/SKILL.md) | Evidence-bound GitHub repo and code-task orchestration distilled from Lauren Tan's pstack: task contract, demonstrated-need skill dispatch, baseline reproduction, PASS/FAIL/NOT_RUN evidence, bounded repair, and autonomy gates (no merge without the owner's explicit go-ahead). Independent of msdmd. Cross-loads `agent-ops` and `github-tests` in prose. |
| [`fresh-making/`](fresh-making/SKILL.md) | Deterministic restoration of derived-artifact consistency from exact inputs. Computes minimal affected closure, verifies outputs independently of executors, records replayable receipts, and keeps unknown freshness visible as `hmmm`. Independent of msdmd. |
| [`app-build/`](app-build/SKILL.md) | Interactive app and web-surface sequence. Installs and loads `msdmd`. Data that must survive a wipe does not live in the preview in-memory store. |
| [`action-calibration/`](action-calibration/SKILL.md) | Chooses the smallest decisive action versus the maximal coherent program, with complete cost vectors, three-outcome branching, frozen escalation rules, and explicit prerequisite/containment boundaries. Includes a [method for identifying rules from repeated structure](action-calibration/references/rule-identification.md). |
| [`wdll/`](wdll/SKILL.md) | Executive task selection and falsifiable completion for spawned or newly-scoped work under uncertainty and constraint. Chooses the consequential job, bounds it by required state transition, and returns changed/proof/next/hmmm. Independent of msdmd. |
| [`repo-audit-repair/`](repo-audit-repair/SKILL.md) | Evidence-led repository auditing and authorized repair from exact starting identity through classified findings, truthful gates, owning-layer fixes, and authoritative terminal verification. Independent of msdmd. |
| [`construction-recovery/`](construction-recovery/SKILL.md) | Recovers declared construction performance after substitutions, using exact source evidence and explicit discrepancy status. |
| [`github-tests/`](github-tests/SKILL.md) | Behavioral test strategy and GitHub CI audits: discovery, failure-sensitive assertions, exact run evidence, required gates, release artifacts, isolation, security, and resource cost. |
| [`skill-build/`](skill-build/SKILL.md) | Skill authoring and compliance workflow. Guides agents through the question set for creating or revising skills, choosing metadata-block vs procedural shape, designing individualized test suites, and bringing existing skills into a shared compliance pattern. Independent of msdmd. |
| [`skill-usage/`](skill-usage/SKILL.md) | Evidence-bearing local usage maturity. Counts material skill invocations, preserves unknown outcomes as `hmmm`, and separates nominal exposure from effective maturity across experimental, field-test, operational, reliable, and daily-use designations. Independent of msdmd. |
| [`ssh-automation/`](ssh-automation/SKILL.md) | Fail-closed SSH scripting and terminal-delivery doctrine. Preserves endpoint identity, verified host trust, explicit authentication, local/remote shell boundaries, stdin and PTY semantics, bounded retries, idempotent activation and rollback, and child-shell containment for one-box Cloud Shell pastes. Independent of msdmd. |
| [`vm-mcp/`](vm-mcp/SKILL.md) | Private VM MCP control plane. Gives MCP-capable agents bounded VM file/shell contact without exporting SSH credentials: loopback-only Streamable HTTP, non-root execution, systemd host-write confinement, cloud-metadata denial, read-only-first rollout, and explicit `hmmm` around client tunnel/write capability. Independent of msdmd. |
| [`sql-queries/`](sql-queries/SKILL.md) | Correct, performant SQL across major warehouse dialects (Snowflake, BigQuery, Databricks, PostgreSQL): dialect reference, CTE/window patterns, optimization, debugging checklist. Imported from `anthropics/knowledge-work-plugins` (Apache-2.0); see `ATTRIBUTION.md`. Independent of msdmd. |
| [`statistical-analysis/`](statistical-analysis/SKILL.md) | Statistical methods for analyses: descriptive stats, assumption checks, hypothesis testing, outlier detection, effect sizes, and plain-language interpretation. Imported from `anthropics/knowledge-work-plugins` (Apache-2.0); see `ATTRIBUTION.md`. Independent of msdmd. |
| [`explore-data/`](explore-data/SKILL.md) | Dataset profiling: shape, grain, null/duplicate/quality checks, distributions, and which dimensions and metrics merit analysis. Imported from `anthropics/knowledge-work-plugins` (Apache-2.0); see `ATTRIBUTION.md`. Independent of msdmd. |
| [`validate-data/`](validate-data/SKILL.md) | Pre-share QA of analyses: methodology, accuracy, and bias checks; reproduce key numbers independently; attack conclusions before sign-off. Imported from `anthropics/knowledge-work-plugins` (Apache-2.0); see `ATTRIBUTION.md`. Independent of msdmd. |
| [`data-visualization/`](data-visualization/SKILL.md) | Effective chart-building doctrine with Python (matplotlib, seaborn, plotly): chart-type selection, honest encoding, accessibility. Only `SKILL.md` is imported from `anthropics/knowledge-work-plugins@94e1a08`; the whole `SKILL.md`, including its local additions, is Apache-2.0. The four information-design extension files (skill-lib `868de86`) are original under MPL-2.0; see `ATTRIBUTION.md`. Independent of msdmd. |

## Support this work

skill-lib is MPL-2.0 and free to embed. If msdmd or these skills saved you
time, effort, or energy, you can route some of it back:
**[Cash App](https://cash.app/$wayseer00)**.

The work asks no faith — run the checkers and watch them pass. What support
funds is continuation: the checkers stay maintained, the skill families keep
growing, and the conventions stay free for the next person who needs them
early enough to matter.

## Install as a Claude Code plugin marketplace

This repo doubles as a Claude Code plugin marketplace
(`.claude-plugin/marketplace.json`). From any Claude Code session:

```shell
/plugin marketplace add The-Interdependency/skill-lib
/plugin install skill-lib@skill-lib
```

Skills load namespaced (e.g. `/skill-lib:msdmd`). The vendored-copy install
path (`.agents/skills/<skill-name>/`) remains the canonical convention for
org repos; the marketplace route is for direct use and outside adopters.

## Install as a Codex plugin

The repository root is a Codex plugin. Its
`.codex-plugin/plugin.json` exposes generated adapters under `skills/`.
Each adapter loads its canonical root `*/SKILL.md`, keeping the existing root
skill as the sole doctrine source while making every registered skill
installable through Codex.

Canonical `SKILL.md` frontmatter is the trigger authority. `skills.json` repeats
each description only as a checked index field; the drift gate requires exact
agreement, and generated adapters read the canonical frontmatter directly.

During local plugin testing, place this repository behind a Codex local
marketplace entry, install `skill-lib`, then begin a new conversation. The
installed plugin exposes every skill in `skills.json`.

Usage maturity is local and contains no prompt text. Each material skill use
loads `skill-usage`, which records into `$PLUGIN_DATA/usage.json`:

```bash
python "$PLUGIN_ROOT/tools/skill_usage.py" record canon \
  --state "$PLUGIN_DATA/usage.json" \
  --outcome hmmm

python "$PLUGIN_ROOT/tools/skill_usage.py" status \
  --state "$PLUGIN_DATA/usage.json"
```

Outside an installed plugin, omit `--state` to use
`.skill-lib/usage.json`. See `skill-usage/SKILL.md` for the
designation thresholds, quality caps, critical-failure handling, and the
documented automation boundary.

After changing `skills.json` or canonical skill metadata, rebuild and check the
Codex adapters:

```bash
python tools/build_codex_plugin_skills.py --apply
python tools/build_codex_plugin_skills.py --check
```

## VM and Google Cloud launchers

The canonical `ai.sh` launcher lives at `tools/ai.sh`. It runs on Termux,
reaches the `a0` VM through the SSH host alias `a0`, and manages the remote
`a0` tmux session. The parent `tools/work.sh` adds Ubuntu-hosted Google Cloud
access without changing that AI route. Install both commands into the caller
PATH without copying their implementations:

```bash
bash tools/install_ai.sh
```

On Termux the installer symlinks `ai.sh` and `work.sh` into `$PREFIX/bin`;
elsewhere it falls back to `~/.local/bin`. `ai.sh status` reports remote pane state,
`ai.sh restart deepcode` restarts the selected DeepCode pane, and pane output
persists on the VM under `~/.local/state/a0/logs`. `ai.sh keys` reports OpenBao
readiness and provider presence without printing values. The vault helper
retrieves credentials only inside the selected agent's child environment.
`ai.sh github set` accepts a replacement GitHub token at a hidden terminal
prompt and stores it in OpenBao; `github status|check` reports presence or
authentication. See [vault setup and GitHub refresh](tools/A0-VAULT.md).

Run `work.sh` for the combined menu, or `work.sh cloud` for Google Cloud Shell
through Ubuntu. See [launcher usage and repository-managed updates](tools/WORK.md).

## Maintenance tools

Pure-stdlib helper scripts live in [`tools/`](tools/README.md). The small
`llms/` package exists only to provide the `python -m llms.build` command.

```bash
python tools/check_skill_lib_drift.py --warnings-fail
python tools/check_skill_compliance.py --warnings-fail
python tools/char_compress_check.py
python tools/propagate_skills.py ../target-repo          # dry-run
python tools/propagate_skills.py ../target-repo --apply  # copy local files
python -m llms.build --root . --out llms.txt             # dry-run
python -m llms.build --root . --out llms.txt --apply     # write generated file
python -m llms.build --root . --out llms.txt --check     # drift gate
```

The drift checker compares skill directories, canonical frontmatter,
`skills.json`, `README.md`,
`ORG_DISTRIBUTION.md`, `AGENTS.md`, and `CLAUDE.md`. The skill compliance
checker also rejects explicitly superseded vendored skills. The skill compliance
checker enforces baseline `skill-build` invariants and reports softer
normalization guidance as warnings. The propagation helper updates canonical
files in a checked-out target repo, preserves repo-local additions, and removes
retired canonical files only when the target's cited prior source proves their
identity. The char-compress runner
executes preservation fixtures for negation, quantifier, order, values,
statuses, secrets, `hmmm`, and unearned theorem/status leakage. The llms-build
runner generates the root `llms.txt` from `LLMS` blocks and can fail on drift in
`--check` mode.

|∆|Implementation status: this repo ships the universal msdmd parsers, the
schema-2 native-and-supplemental collector, a partial Python per-module metadata
reader, skill specifications, selected pure-stdlib helper tools, and the
`llms-build` runner. Most other application skills define runner contracts for
consuming repos; they do not ship standalone executors here unless a helper file
exists in that skill directory or package.| ∆|

## The core idea

**Consume declarations where they already live; do not demand a second copy.**
A docstring can own symbol documentation, a package manifest can own package
metadata, and a native ownership file can own review rules. MSDMD preserves
source identity and scope while making this information available to shared
collection consumers. Supplemental MSDMD blocks express remaining obligations.

Native-first coverage measures required information, not compulsory block
adoption. Missing blocks, genuinely missing information, unsupported readers,
conflicting declarations, and unverified behavior remain separate findings.
The affected application skills and their load-bearing descriptions apply the
same native-first coverage rule without removing their semantic obligations.

The universal parsers remain block readers for supplemental MSDMD blocks.
`msdmd/collect.py` defaults to schema 2 and integrates native source/document
facts through `msdmd/readers.py` while preserving unsupported conventions and
unknown fields as visible findings. The separate `msdmd/module_projection.py`
runner implements a bounded native slice for Python symbols, signatures,
decorators, docstrings, and structurally attached comments, using the versioned
`msdmd/module-projection.schema.json` JSONL format.
`skills.json` keeps the shipped collector discoverable as `runnable`, with
`runner_scope: native-and-supplemental`, while `native_ingestion` is separately
marked `implemented-subsets` with its exact supported scope. Cross-source
semantic reconciliation, build/compiler context, arbitrary language completeness,
and independent signature/evidence verification remain implementation work. See
the [helper limitations](msdmd/SKILL.md#hmmm).

## Supplemental block syntax (universal)

```python
# === <BLOCK_NAME> ===
# id: <unique_snake_case_id>
#   <field>: <value>
#   <field>: <value>
#
# id: <next_entry_id>
#   <field>: <value>
# === END <BLOCK_NAME> ===
```

The comment marker (`#`, `//`, `--`, etc.) is whatever's idiomatic for
the file's language. The fence text and field structure are identical
across languages. See [`msdmd/SKILL.md`](msdmd/SKILL.md) for the
authoritative spec.

## Extending the lib

Skills come in two kinds. Pick the right one for what you're adding.

**Metadata-block skills** apply `msdmd` to a domain's required information,
native owning sources and optional supplemental syntax (`doc-build`, `cap-build`,
`deps-build`, `owner-build`, `test-build`, `meta-module-build`, `risk-boundary-build`,
`ratios`, `manifest`, `llms-build`, and `typed-meta-frontend` are the existing examples).
The historical kind label does not make custom blocks compulsory.
To add one:

1. Define the required information and its owning scopes; inventory existing
   native conventions before requesting supplemental declarations.
2. Specify native-reader mappings and support boundaries. Pick a `<BLOCK_NAME>`
   only for information that needs an MSDMD-specific declaration.
3. Specify or implement extraction, reconciliation, information-coverage checks,
   and the executor. Keep the universal parser for the supplemental block path.
4. Author a `SKILL.md` with usage guidance, reader-status boundaries, and tests.

`test-build/` is the canonical worked example. `llms-build/` is the worked
example for a metadata-block skill that also ships a stdlib command module.

**Procedural skills** define an agent behaviour without an `msdmd`
block (`canon`, `domain-claims`, `visitor-intro`, `char-compress`, `agent-instantiation`,
`a0p-instancing`, `plain-lens`, `thought-lens`, `gonol-build`, `ucns-option-selection`, `epac-selection-display`, `meta`, `the-interdependency`,
`interdependent-work-graph`, `stack-update`, `project-incubation-graduation`, `distributed-publication`, `loop-eng`, `agent-ops`, `pstack-orchestration`, `fresh-making`, `action-calibration`,
`repo-audit-repair`, `skill-build`, `skill-usage`, `ssh-automation`, and `vm-mcp`
are the existing examples). To add one:

1. Define when the skill loads (the `description` field in the YAML
   frontmatter is what your harness will read).
2. State the doctrine the skill enforces and the output shape it
   produces.
3. Author the `SKILL.md` as a self-contained behavioural spec — no
   block schema or executor is required.

Whichever kind you add, register it in [`skills.json`](skills.json)
and link it from the table above.

## Testing

Use Python 3.13, matching [CI](.github/workflows/ci.yml), for local collection
generation and the test suite. Native Python facts record the
interpreter's major/minor version, so another version produces collection drift.
Install the reader and VM test dependencies before running the full suite:

```bash
python3.13 -m venv ../skill-lib-venv
. ../skill-lib-venv/bin/activate
python -m pip install -r msdmd/requirements.txt -r vm-mcp/requirements.txt
npm ci --ignore-scripts --prefix msdmd
python -m unittest discover -s tests
```

After changing collection inputs, regenerate with the same interpreter, then
check the stored output:

```bash
python -m msdmd.collect --root . --repo The-Interdependency/skill-lib --snapshot-identity --import-path ./msdmd/collection --out skill-lib_msdmd.ts --strict
python -m msdmd.collect --root . --repo The-Interdependency/skill-lib --snapshot-identity --import-path ./msdmd/collection --out skill-lib_msdmd.ts --strict --check
```

The suite checks skill/index consistency, skills.json semantics, per-skill
spec coverage, SKILL.md frontmatter, README skill links, collection-point
schema, generator, visualizer coverage, universal parser behavior, llms-build
behavior, and parser ratio bookends.

## Versioning and stability

- The msdmd block syntax is treated as a stable contract — breaking
  changes will go through a major version bump.
- Skill executors and field schemas live in their own SKILL.md files and
  may evolve independently.
- The universal parsers (`msdmd/parsers/universal.{py,ts}`) commit to
  pure-stdlib dependencies; you can copy them anywhere.
- The repo-level collection point shape lives at `msdmd/collection.ts`;
  consuming repos can import or copy it for `<reponame>_msdmd.ts`.
- A stdlib collection generator lives at `msdmd/collect.py` and can emit
  `<reponame>_msdmd.ts` from supported native facts and supplemental blocks.
- A stdlib Python native reader lives at `msdmd/module_projection.py` and emits
  deterministic per-module `.msdmd.jsonl` sidecars without executing source.
- A minimal Mermaid visualizer prototype lives at `msdmd/visualize.py` and
  can render collection edges and gaps.
- The `llms-build` runner lives at `llms/build.py` and can generate or check
  root `llms.txt` from `LLMS` blocks.
