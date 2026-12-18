---
name: constructive-frontend-assembly
description: Assemble source-owned capabilities into an executable user or agent front end while preserving required prior behavior. Load this when building a UI, CLI, API or workflow that combines existing operations; when adding capabilities without sacrificing earlier function; or when controls, modes or modules exist but their outputs are disconnected from the claimed combined operation. Do not load for cosmetic UI changes, metadata inventory alone, or an intentionally isolated experiment with no composition claim.
---

# Constructive front-end assembly

The front end translates an authorized request into a working composition of
source-owned operations. Its surface may be graphical, textual or programmatic.
Listing components, exposing their controls or importing their modules does not
establish that they participate in the resulting function.

This is a procedural implementation contract, not a shipped general assembler
or a new metadata dialect. Read `msdmd` and `cap-build` for native declarations
and capability discovery. Use `typed-meta-frontend` when rendering backend-owned
metadata in a TypeScript UI, and `meta-module-build` when a new module is needed.
The consuming project's contracts own the actual composition semantics.

## Core contract

- Build the requested whole through its declared constituents and relations.
  Follow the [construction-performance invariant](https://github.com/The-Interdependency/skill-lib/blob/main/CONSTRUCTION_PERFORMANCE_INVARIANT.md):
  a front end may bind and invoke operations, but cannot substitute a different
  implementation and credit the declared construction for the result.
- Preserve required prior capabilities as operating behavior through additions.
  Preserve their necessary identities, state and relations, not obsolete code
  merely because it exists. Record a replacement's scope and establish its
  supported continuation before retiring the displaced implementation.
- Derive sequential, parallel, recursive, conditional or alternative composition
  from the owning contracts and requested function. Do not silently turn an
  additive request into mutually exclusive modes. Equally, do not chain genuine
  alternatives, contradictory assumptions or incompatible experimental laws.
- Keep declarations, connected execution and verified function distinct.
  A connected path can still implement the wrong transformation. A diagram,
  successful import or run log alone cannot establish the claimed function.

## Workflow

1. **Recover the whole.** Resolve the user-visible operation, current entry
   points, source revisions, domain authority and authorized changes. State the
   required prior behavior and new combined behavior before choosing a UI or
   dispatcher. Existing success evidence belongs to its original inputs,
   conditions and measured quantity.

2. **Locate the constituents.** Inspect the source-owned functions, constructors,
   schemas and contracts. For each required capability, identify its exposing
   entry point, inputs, outputs, meaningful state, dependencies and failure
   behavior. Retain source-qualified identity and unresolved information; reuse
   existing metadata rather than maintaining a second capability registry.

3. **Establish the joins.** Identify the actual producer output and consumer
   input at every required connection. Check the applicable semantics: type,
   identity, units, coordinate frame, scale, ordering, multiplicity, lifetime,
   ownership, effects and permissions. Matching names or scalar types are not
   enough. Resolve adapters at the owning boundary; an unknown conversion or
   missing operation stays `hmmm`, not an invented coercion.

4. **Construct one active path.** Bind those outputs into the real consuming
   calls under the declared composition. Preserve constituent-local structure
   across nesting and promotion. Defer lossy summaries, projections and decisions
   until their owning contract permits them. An earlier verdict is not a
   substitute for the intermediate object needed by a later operation. Handle
   branching, repeated participation and feedback explicitly; cycles need a
   declared state/iteration rule, not an accidental topological sort failure.

5. **Expose the working assembly.** Make the public entry point execute the
   selected composition, including its required dependencies. Derive controls
   from that same contract; expose actual bindings, incompatible choices and
   incomplete connections where they matter to the user. Distinguish an available
   component from an active participant and a diagnostic from a contributor to
   the result. Do not hide required operations behind forgotten defaults or
   flags. Respect backend validation, authorization, state and error handling;
   a visible control grants no new permission. Preserve drafts and recoverable
   state when an assembly cannot run.

6. **Check continuity and interaction.** Exercise required old behavior and the
   new combination through the public path. Follow meaningful intermediate
   objects into their consumers. Use a valid contrasting input, a missing-edge
   check or another discriminating intervention to expose decorative calls and
   unused outputs. Choose evidence where the relation matters: legitimate
   cancellation, invariance or a conditional inactive branch need not change
   the final value. Observe the affected intermediate relation in those cases.
   Direct checks can establish this without adding a permanent test suite.

7. **Complete the change.** Reconcile the active route, its usage instructions
   and the capability inventory. For each required prior capability, report
   preserved, replaced with demonstrated continuation, deliberately retired
   within authorization, or unresolved. A diagnostic retained for comparison
   does not count as integration. Remove demonstrated deprecated routes once
   their required continuation is established. Do not repair a missing join by
   changing the stated objective or weakening its acceptance condition.

## Verification

Use evidence appropriate to the actual consuming system:

| Claim | Evidence that can fail |
|---|---|
| The public surface runs the composition | Invoke that surface with inputs requiring the combined operation; inspect the resulting artifact or behavior. |
| A selected constituent participates | Follow its meaningful output into the consuming operation; a deliberately disconnected or wrong binding is detected. |
| Prior capability survives | Re-exercise its required behavior under stated compatibility conditions, including through the new route where integration is claimed. |
| The combination adds function | Show a case requiring the declared interaction, rather than counting independent successful calls. |
| Invalid assembly is handled | A relevant incompatible join, missing dependency or unauthorized effect produces an actionable failure without silently switching algorithms. |
| A result improved | Compare the same task, metric, denominator and controls; report coverage, exclusions, ambiguity and failures separately. |

Composition can create effects unavailable to isolated components. Do not infer
multiplicative numerical improvement from the number of assembled operations;
measure the resulting function. Preserve a useful observed capability while its
mechanism is investigated, without upgrading that observation into a theorem.

## Output shape

Deliver the working patch and runnable public invocation or interaction. Explain:

- which source-owned outputs feed which operations;
- what prior capability remains active, what changed, and any replacement;
- what the combined operation now does, with direct evidence and its limits;
- which joins, effects or outcome claims remain `hmmm`.

Use existing native configuration, manifests or source code as the assembly's
authoritative representation. A compact connection table is useful for review,
but must describe the implementation rather than becoming a parallel runtime.

## Usage guidance

“Add checksum generation to the existing normalizer, then export the normalized
message and its checksum together” requires the checksum operation to consume
the normalizer's output and the exporter to consume both. Three buttons that
independently run normalize, checksum and export do not fulfill that request.
Preserve the normalizer's supported standalone behavior; demonstrate the new
combined invocation with input whose normalization changes the checksum.

For a field construction whose contract requires interference before support,
assemble the native fields and their applicable transformations before invoking
the support operation. Do not combine already-thresholded verdicts and label it
field interference. Whether an older transformation is compatible, subsumed or
needs replacement must be established at its native owner. This example does
not select a geometric law or a universal ordering for unrelated operations.

An explicitly requested comparison between incompatible algorithms remains an
alternative-mode experiment. Render or expose both honestly; do not claim their
coexistence implements a combined algorithm. Cosmetic layout changes alone do
not activate this assembly workflow.

## Anti-patterns

- Treating a menu, plugin inventory, import graph or retained source file as
  evidence that capabilities operate together.
- Running every constituent but ignoring its output, reconstructing it from a
  label, or silently replacing its native operation in the front end.
- Promoting a new default while required previous behavior survives only as an
  unused diagnostic, without an explicit continuation or retirement decision.
- Forcing all earlier experiments into a vote, filter chain or scalar score
  without a source-owned composition contract.
- Calling higher retention improved selection, or comparing percentages with
  different denominators while concealing admitted alternatives.

## hmmm

Concrete assembly syntax, semantic adapters and executable validation belong to
the consuming project. This skill supplies the construction workflow; it does
not establish that an arbitrary set of capabilities is composable or sufficient.
