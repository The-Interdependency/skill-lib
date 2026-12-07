---
{"qualification": {"profile": "rule-scorer/1", "requirements": [
  {"id": "signature-equivalence", "case": "distinct-contexts-same-signature", "excerpt": "Retain two discovery IDs and count their identical predictions and observation once."},
  {"id": "distinct-signatures", "case": "distinct-signatures", "excerpt": "Distinct prediction signatures remain distinct and their discovery elimination order is preserved."},
  {"id": "ambiguous-survivors", "case": "ambiguous-discovery", "excerpt": "A unique validation survivor does not resolve ambiguity in discovery."}
]}}
---

# Identify a rule from recurring structure

Use this method when several explanations fit the same observed behavior and selecting one would change a prediction, a check, or a repair. It applies to deterministic predictions over a stated domain. For noisy measurements, establish an error model and an acceptance criterion before counting disagreements.

1. **Choose what must be preserved.** Pin the source revision and the operation being predicted. State what the observer can distinguish, such as membership in an activation, order of execution, or refusal. Record which geometric details matter at this scale, including direction, kind, arity and boundary conditions. If proposing a shorter representation, name what must reconstruct exactly and count the space used by rules, parameters and exceptions.
2. **Freeze the alternatives and reserve cases.** Give each candidate a prediction for every case. Include a simpler rival that explains the repetition already seen. Reserve cases by underlying structure or source before consulting their outcomes. State any prior exposure and shared dependencies. A renamed copy counts as the same shape when renaming preserves everything the prediction uses.
3. **Find a disagreement.** Start with real observations. Discard each candidate contradicted by the observable outcome. Choose the least costly admissible case on which survivors differ. Change one load-bearing relation, direction, boundary or scale where possible. Replay an identical observation as a negative control. For deterministic rules, that replay must eliminate zero additional candidates. Count a refusal only when the operation actually ran and refused. Leave a missing observation unresolved.
4. **Locate critical mass for this decision.** Record the candidates remaining before and after each case. One survivor among competing candidates identifies a rule *within the frozen family*. A lone proposal still needs a rival. Several survivors leave the choice unresolved. Zero survivors falsify the family under the stated observations. If all survivors agree across the entire allowed domain, report the shared prediction and their observational equivalence there. Claim a *minimum* witness set only after checking all smaller sets or proving a lower bound.
5. **Try to break the survivor.** Freeze its predictions and evaluate held-out cases against a separately attributable witness, such as the public operation's actual output. Report shared or novel shapes, mismatches and unobserved cases. Then introduce a plausible rival that differs at the next scale, across another boundary, or on an omitted variable. A failed holdout or a revised candidate starts a new discovery round with fresh holdouts.
6. **Turn the rule back on the source.** Predict one outcome that successful replay of the source alone could miss. Compare the governing requirement, the machine declaration and the observed operation. Localize the first disagreement. Change the owning source in isolation and repeat the original failure plus a case that must remain distinct. A uniquely predicted missing relation licenses a repair once an independent requirement or witness supports it. Keep competing repairs in `hmmm` until a test distinguishes them.

Report source and scope, frozen alternatives, independent evidence, survivor counts, the decisive case, held-out failures, repair and boundary in enough detail to replay the decision.

## Catalog example

At skill-lib revision `9f96af7`, 32 real activation roots left 11 of 35 specified rules. A hundred replays of each left 11. A mixed reciprocal pair activated both skills. A three-skill loop of prerequisites refused. Together with the real activation of `distributed-publication`, those cases distinguished one candidate. A new rival that stopped detecting prerequisite loops after three skills first failed on a four-skill loop.

The `stack-update` instructions supplied an independent expectation: every structural Stack mutation needs `interdependent-work-graph`. The catalog returned only `stack-update`. Adding the directed co-load in a temporary catalog delivered the companion, preserved the reverse request, and caused refusal when the companion was unavailable. Pin historical counts to the revision that produced them. The current catalog can be checked through `tests/test_mcp_catalog.py`.

## Replay a prediction table

From the repository root, run:

```sh
python action-calibration/scripts/identify_rules.py action-calibration/examples/rule-identification.json
```

The helper lists which rules each discovery case eliminates, freezes the survivors, and checks their held-out predictions. The example measures a UTF-8 decoder using valid, invalid and truncated input. Keep the source of each observation with the experiment. Choosing credible rivals, recognizing equivalent shapes and obtaining independent observations remain the experimenter's work.

**hmmm** What plausible rule would pass every case collected so far and make a different prediction on the next one?

## Executable qualification

The following observable requirements constrain the scorer:

- Retain two discovery IDs and count their identical predictions and observation once.
- Distinct prediction signatures remain distinct and their discovery elimination order is preserved.
- A unique validation survivor does not resolve ambiguity in discovery.

The native frontmatter maps these three source-owned requirements to independent
process observations in the `rule-scorer/1` profile. This mapping is declared,
not inferred from unrestricted English. The observation contract owns expected
values independently of the implementation and compares the same cases across
interpreted Python (UCHC/EDCM), CPython, native Rust, and reverse-generated
Python. An unaffected case must survive a controlled semantic edit; a refused
source or unavailable evaluator never counts as a passing run. See the root
README for the pinned producer roles and invocation.
