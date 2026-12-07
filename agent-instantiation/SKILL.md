---
name: agent-instantiation
description: A0 Forge agent creation, PTCNA state forks and archived Python sub-agent execution. Load this when tracing creation, run lineage, spawn caps, the spawn executor, fork/absorb/converge, agent naming, logs, checkpoints, or recursive spawning research. For a0-betatest archive/backend use a0p-instancing; its archive/_legacy_a0 snapshot preserves an earlier worker. Do not load for ordinary LLM-call work.
---

# Agent instantiation in A0

## Scope and source boundary

Use the repository and revision to select a lifecycle. In A0 at [39ca3da](https://github.com/The-Interdependency/a0/tree/39ca3daef999129668bbb1918eda0280e8a6a557), the application runs from `apps/`. The Python worker is preserved under `archive/`. PTCNA owns the state algebra. Proposed Stack research on recursive task execution belongs in [`stack/research/agent-spawning/`](https://github.com/The-Interdependency/stack/tree/main/research/agent-spawning). A0 remains the owner of its application routes.

## Workflow

1. **Create a Forge agent.** `POST /api/agents` accepts a template and an optional owned `parentId`. It creates an agent, conversation, participant and module, records lineage, and attempts to initialize PTCNA state. Inspect `ptcnaError` independently of the HTTP creation status. The normal execution entry point is a separate `POST /api/conversations/:id/runs` using the bound participant. See [Forge routes](https://github.com/The-Interdependency/a0/blob/39ca3daef999129668bbb1918eda0280e8a6a557/apps/server/src/index.js#L729-L805) and the [creation and run test](https://github.com/The-Interdependency/a0/blob/39ca3daef999129668bbb1918eda0280e8a6a557/tests/issue119/agent-execution.js#L85-L115).
2. **Fork or merge state.** `POST /api/agents/:id/fork` inserts a child with parent/root lineage and calls the PTCNA sidecar. This path does not create the child's participant, conversation, module or scheduled task. The absorb and converge routes also act on producer state. Verify the state receipt separately from any executed child task. See [state routes](https://github.com/The-Interdependency/a0/blob/39ca3daef999129668bbb1918eda0280e8a6a557/apps/server/src/index.js#L832-L869) and [PTCNA adapter](https://github.com/The-Interdependency/a0/blob/39ca3daef999129668bbb1918eda0280e8a6a557/apps/server/src/ptcna.js#L29-L39).
3. **Trace historical task execution.** In the [archived services](https://github.com/The-Interdependency/a0/tree/39ca3daef999129668bbb1918eda0280e8a6a557/archive/python/services), `tools/sub_agent_spawn.py` checks tier-scoped depth, fanout and concurrent-live caps, derives run lineage and attempts to insert a queued `agent_runs` row with status `running`. If insertion fails, the [archived handler](https://github.com/The-Interdependency/a0/blob/39ca3daef999129668bbb1918eda0280e8a6a557/archive/python/services/tools/sub_agent_spawn.py#L144-L183) logs the error yet returns `spawned`. Require the durable row before counting a child. `spawn_db.py` claims it with a PostgreSQL row lock. `spawn_executor.py` binds run context, supports `single` orchestration, runs an `AgentInstance` with tools, and records completion, failure or retry. The queue records `run_id`, `parent_run_id`, `root_run_id` and depth. `run_logger.py` and `spawn_sweep.py` handle run events and stale claims.
4. **Trace historical state separately.** That worker tries to fork the **primary** state and absorb the resulting child after inference. Its process-local registry in `agent_lifecycle.py` maps child names to `PTCNAState` and run metadata. [`PTCNAStateMerge`](https://github.com/The-Interdependency/a0/blob/39ca3daef999129668bbb1918eda0280e8a6a557/archive/python/engine/ptcna_state.py#L314-L334) delegates fork, absorb and converge to producer `ptcna.neural.merge.InstanceMerge`. Faced with an unavailable primary or a state operation failure, the worker can record a diagnostic and still finish inference. A terminal `completed` row alone cannot establish a successful state merge. The separate `sub_agent_merge` tool updates run status and archives logs.
5. **Verify recursion as execution.** Bind nontrivial child work to the objective and proof in `wdll/SKILL.md`. Demonstrate that a running child actually requested a grandchild, the grandchild executed, the parent received its result, and an over-limit request was refused. Record each actor and run ID. Manual insertion of a three-level lineage only covers bookkeeping.

## Historical consumers

- [a0ucns](https://github.com/The-Interdependency/a0ucns/blob/2e77ed603add0360cf027205853cfa61f573943d/README.md) is deprecated and preserves older trees under `archive/`. Cite the pinned tree when reproducing an older result.
- [a0-betatest](https://github.com/The-Interdependency/a0-betatest/blob/d30b25c9dcfdcce87dfbe3de9bf72fb3ac309a5d/README.md) is also deprecated. Its [earlier worker](https://github.com/The-Interdependency/a0-betatest/tree/d30b25c9dcfdcce87dfbe3de9bf72fb3ac309a5d/archive/_legacy_a0/python) used a persistent `PCNAEngine` and local `engine/merge.py:InstanceMerge`. In that revision, fork copies and perturbs tensors, absorb blends and retires the donor, and converge updates both peers. The merge weights, noise scales and millisecond-based fork seed belong to that snapshot. Its separate per-user agent bank and volatile memory contexts in `archive/backend/` follow [a0p-instancing](../a0p-instancing/SKILL.md).

The [earlier lifecycle guide](https://github.com/The-Interdependency/skill-lib/blob/b3bcb5f51c19dd9f5e61a38a4d7cb72af178c9cc/agent-instantiation/SKILL.md) records the older singleton boot, all-or-nothing checkpoint restoration, write-route approval, and naming conventions. Read its paths and numerical examples against the pinned earlier worker.

## Canonical agent nomenclature

The maintainer-defined identity grammar for an a0 agent is:

```
username( a0( <energy / inference provider> ) <auditor / teacher / …> )
```

- Inside `a0( … )` is the **energy / inference provider** — the LLM that
  supplies compute, or `zfae` when the **native inference engine** is the
  source. Read this slot as "what thinks".
- The trailing token (optional) is the **auditor / teacher / other special
  access** layered over that energy. The slot is open-ended — "other special
  access yet to evolve".
- The outer `username( … )` names the **owning user**.

| Identity | Energy / inference | Auditor / teacher |
|---|---|---|
| `a0(gpt 5.5)` | gpt 5.5 | — |
| `a0(gemini 3.5)gpt5.5` | gemini 3.5 | gpt 5.5 (auditor) |
| `a0(zfae)` | native ZFAE engine | — |
| `a0(zfae)gpt 5.5` | native ZFAE engine | gpt 5.5 (teacher / auditor) |

The historical Python naming helpers emit `a0({model})zfae` and `a0({model})zeta{index}`. Their slot/index serves a different role from the auditor in the grammar above. Keep the human-facing name, runtime instance ID and durable run lineage distinct. The mapping from a child index to the owner/energy/auditor grammar remains unresolved.

## Anti-patterns

- Calling a state-fork receipt proof of a scheduled child or a successful model tool loop.
- Importing an archive into the current A0 runtime or transferring the producer's algebra into the worker.
- Inferring inherited authority, budget enforcement or restart recovery from a parent ID.

## hmmm

The pinned Forge routes and archived worker do not establish end-to-end recursive worker execution in the current app. Record the smallest reproduction, source pins and missing receipt when this claim is tested.
