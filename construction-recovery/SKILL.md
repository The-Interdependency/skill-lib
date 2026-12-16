---
name: construction-recovery
description: Organization-wide recovery process for constructs whose claimed functions were performed by external mechanisms rather than their declared constructions. Load this when auditing skill-lib, UCNS, UCHC, Stack, EDCM, Weave, AHBG, A0, or related repositories for construction-performance substitutions; when producing an architectural discrepancy ledger; when classifying existing work as SURVIVED, FALSIFIED, UNRESOLVED, BLOCKED, or DEPRECATED; or when establishing independent verification that fails on substitution. Do not load for ordinary feature work, routine refactors under already-closed constructions, or measurement of already-verified outputs.
---

# construction-recovery

## Authority

```text
construction-performance invariant = audit predicate
repository artifacts (CANON, skill declarations, construction contracts, source history) = primary authority
conversation transcripts = secondary, bounded, hmmm-marked supplement
skill-lib = recovery process and classification
```

Load [`CONSTRUCTION_PERFORMANCE_INVARIANT.md`](../CONSTRUCTION_PERFORMANCE_INVARIANT.md) before any audit item. The invariant is the decision rule.

## Workflow

1. Suspend new feature development and automatic merges in the audited repositories until the first discrepancy ledger is produced. Preserve source, history, experiments, and reports. Establish a recoverable baseline commit before modification.
2. Recover architectural declarations from repository artifacts first. Conversation extraction is secondary and must be marked `hmmm` where model substitution is possible. Declarations take precedence over implementation-derived interpretations.
3. Audit in dependency order:

   | Priority | Repository | Audit target |
   |----------|------------|--------------|
   | 1 | skill-lib | Instruction fidelity and enforcement |
   | 2 | UCNS | Mathematical and geometric foundations |
   | 3 | UCHC | Glyph, semantic, and functional construction |
   | 4 | Stack | Composition, grammar, and cross-repository dependencies |
   | 5 | EDCM | Measurement fidelity |
   | 6 | Weave | Encryption and recovery |
   | 7 | AHBG | Integrated functionality |
   | 8 | A0 | Agent execution and orchestration |

4. For each claimed function, apply the construction-performance invariant: do the intermediate objects produced by the declared construction carry the transformation, or do they label a transformation performed by another substrate?
5. Derive consumption and emission graphs from actual source. Cross-check against MSDMD declarations and the recovered architecture.
6. Require an independently derived executable check that fails when the substitution is present. The check itself must not perform the claimed function by conventional means and then verify the label. If that observation cannot be made without re-opening the substitution channel, the item is UNRESOLVED.
7. Classify each component:

   - **SURVIVED**: intermediate objects carry the transformation; independent check fails on deliberate substitution.
   - **FALSIFIED**: substitution demonstrated; function does not occur in the declared construction.
   - **UNRESOLVED**: geometric or structural step not yet closed; check cannot yet observe without external performance.
   - **BLOCKED**: missing authority, source, or dependency required for the audit.
   - **DEPRECATED**: superseded; remove from active execution.

8. Produce the first deliverable: an organization-wide architectural discrepancy ledger connecting original declarations to actual implementation and identifying the earliest demonstrable divergence.
9. Repair at the owning layer. Resume feature development only on SURVIVED items or explicitly scoped repairs listed in the ledger. Use resumable checkpoints.

## Verification authority

```text
declarations
-> executable architectural constraints
-> implementation agent
-> independent verifier
-> falsification and comparison
-> verified → eligible for merge
-> discrepancy → report and repair
```

The implementing agent must not unilaterally reinterpret the requirement, redefine success, or weaken verification.

Deliberately introduce the previously undetected substitutions. If the verification system accepts them, the verification system requires repair before further claims.

## Reporting

Every subsequent sitrep distinguishes:

- actual construction (intermediates carry the transformation),
- demonstrated utility (output exists by any mechanism),
- unresolved discrepancies.

No percentage of completion without a defined denominator. No claim of architectural correctness based solely on passing CI.

## Anti-patterns

- Treating conversation summaries as authoritative declarations when repository artifacts exist.
- Scoring a geometrically well-formed object as SURVIVED when the function is performed externally.
- Writing a test that itself performs the claimed function by conventional means and then checks the label.
- Auditing a downstream repository before its geometric or structural dependency is closed or classified.
- Resuming unrestricted feature development before the first discrepancy ledger exists.
- Allowing the implementing agent to redefine the success criterion.
- Omitting `hmmm` for unresolved geometry or incomplete conversation recovery.

## hmmm

- Completeness of historical conversation retrieval as secondary evidence.
- Exact form of an independent check that observes geometric intermediates carrying a transformation without itself becoming a new external witness.
- Time-box duration for the development suspension once the first ledger is produced.
- Propagation of this skill into consuming repositories before their next audit cycle.
